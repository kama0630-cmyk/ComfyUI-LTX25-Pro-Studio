"""Core studio controllers for ComfyUI-LTX25-Pro-Studio.

Pure Python / PyTorch / NumPy / PIL / OpenCV / stdlib wave — zero extra pip dependencies.
All frame counts snap strictly to LTX-2.5's 8k + 1 temporal grid and Stage 2 sizes snap to 64px
so Stage 1 (half-resolution) is always cleanly aligned to 32px.
"""

from __future__ import annotations

import gc
import json
import logging
import math
import os
import re
import time
import wave

import torch

LOGGER = logging.getLogger("LTX25ProStudio")

CATEGORY = "LTX-2.5 Pro Studio"


class _AnyType(str):
    def __ne__(self, other: object) -> bool:
        return False


ANY = _AnyType("*")

LTX_MODES = [
    "1: T2V (Text + Audio)",
    "2: I2V (1 Image + Audio)",
    "3: FLF (Start -> End)",
    "4: 1-Click Loop (Start = End)",
    "5: A2V Audio Lipsync (Img + Voice)",
    "6: Multi-Keyframe Guide (Start/Mid/End)",
    "7: Ingredients (Char+Setting Sheet)",
    "8: V2V Control (Pose / Depth / Canny / Motion)",
]

SIGMAS_S1_OFFICIAL = "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"
SIGMAS_S2_FAST_3ST = "0.85, 0.7250, 0.4219, 0.0"
SIGMAS_S2_CRISP_6ST = "0.85, 0.7875, 0.7250, 0.5735, 0.4219, 0.211, 0.0"
SIGMAS_S2_CINEMA_8ST = "0.85, 0.7875, 0.725, 0.65, 0.5735, 0.5, 0.4219, 0.211, 0.0"
SIGMAS_S2_ACTION_8ST = "0.85, 0.7875, 0.725, 0.65, 0.5735, 0.4219, 0.3165, 0.211, 0.0"
SIGMAS_S2_ANTIFLICKER = SIGMAS_S2_FAST_3ST


def _eff_mode(mode, mode_override=None) -> str:
    """Single source of truth: a linked `active_mode` string (from KeyframePrep) wins over the widget text."""
    ov = str(mode_override or "").strip()
    if ov and ov[0].isdigit():
        return ov
    return str(mode or "")


def _align_to(val: float, step: int = 64, mode: str = "round") -> int:
    s = max(16, int(step))
    if mode == "floor":
        return max(s, (int(val) // s) * s)
    return max(s, int(round(val / float(s))) * s)


def _snap_ltx_frames(raw_frames: int) -> int:
    """Snap target frame count to LTX-2.5's valid 8k + 1 grid (min 9)."""
    raw = max(9, int(raw_frames))
    k = max(1, int(round((raw - 1) / 8.0)))
    return max(9, k * 8 + 1)


def _snap_ltx_frames_from_sec(duration_sec: int | float, fps: int = 24) -> int:
    raw = max(9, int(round(float(duration_sec) * float(fps))))
    return _snap_ltx_frames(raw)


def _sanitize_shot_name(raw_name: str) -> str:
    cleaned = re.sub(r'[:/\\*?"<>|\r\n\t]+', "_", str(raw_name or "").strip())
    cleaned = cleaned.strip(" ._")
    return cleaned or "ltx25_shot_01"


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _eye_aspect_ratio_106(lm106) -> float:
    import numpy as np

    rw = float(np.linalg.norm(lm106[39] - lm106[35]))
    rv = (
        float(np.linalg.norm(lm106[41] - lm106[36]))
        + float(np.linalg.norm(lm106[40] - lm106[33]))
        + float(np.linalg.norm(lm106[42] - lm106[37]))
    ) / 3.0
    r_ear = rv / max(rw, 1e-6)

    lw = float(np.linalg.norm(lm106[93] - lm106[89]))
    lv = (
        float(np.linalg.norm(lm106[95] - lm106[90]))
        + float(np.linalg.norm(lm106[94] - lm106[87]))
        + float(np.linalg.norm(lm106[96] - lm106[91]))
    ) / 3.0
    l_ear = lv / max(lw, 1e-6)
    return 0.5 * (r_ear + l_ear)


def _gaussian_smooth_1d(vals: list[float], sigma: float) -> list[float]:
    import numpy as np

    if len(vals) <= 1 or sigma <= 0.0:
        return list(vals)
    radius = max(1, int(math.ceil(3.0 * sigma)))
    x = np.arange(-radius, radius + 1, dtype=np.float32)
    kernel = np.exp(-0.5 * (x / sigma) ** 2)
    kernel /= kernel.sum()
    arr = np.asarray(vals, dtype=np.float32)
    padded = np.pad(arr, radius, mode="edge")
    return np.clip(np.convolve(padded, kernel, mode="valid"), 0.0, 1.0).tolist()


def _select_onnx_providers() -> list[tuple[list[str], int]]:
    candidates: list[tuple[list[str], int]] = []
    try:
        import onnxruntime as ort

        avail = set(ort.get_available_providers())
        if "CUDAExecutionProvider" in avail:
            candidates.append((["CUDAExecutionProvider", "CPUExecutionProvider"], 0))
    except Exception:
        pass
    candidates.append((["CPUExecutionProvider"], -1))
    return candidates


def _resample_waveform(wf: torch.Tensor, src_sr: int, dst_sr: int) -> torch.Tensor:
    if src_sr == dst_sr:
        return wf
    try:
        import comfy.audio  # type: ignore

        return comfy.audio.resample(wf, src_sr, dst_sr)
    except Exception:
        pass
    try:
        import torchaudio  # type: ignore

        return torchaudio.functional.resample(wf, src_sr, dst_sr)
    except Exception:
        new_len = max(1, int(round(wf.shape[-1] * float(dst_sr) / float(max(1, src_sr)))))
        return torch.nn.functional.interpolate(
            wf.reshape(-1, 1, wf.shape[-1]), size=new_len, mode="linear", align_corners=False
        ).reshape(*wf.shape[:-1], new_len)


def _ensure_stereo_bcl(audio_dict: dict | None, target_sr: int = 48000) -> torch.Tensor | None:
    if audio_dict is None or not isinstance(audio_dict, dict):
        return None
    wf = audio_dict.get("waveform")
    if wf is None or not hasattr(wf, "shape") or wf.numel() == 0 or int(wf.shape[-1]) == 0:
        return None
    sr = int(audio_dict.get("sample_rate", target_sr) or target_sr)
    out = wf.clone().to(dtype=torch.float32)
    if out.ndim == 1:
        out = out.unsqueeze(0).unsqueeze(0)
    elif out.ndim == 2:
        out = out.unsqueeze(0)
    out = out[:1]
    if out.shape[1] == 1:
        out = out.repeat(1, 2, 1)
    elif out.shape[1] > 2:
        out = out[:, :2, :]
    if sr != target_sr:
        out = _resample_waveform(out, sr, target_sr)
    return out


class LTX25StudioAutoSize:
    """Computes 64px-aligned Stage 2 & 32px-aligned Stage 1 sizes plus LTX-2.5 8k+1 frame count."""

    PRESETS = [
        "Auto from Image",
        "3:4 Portrait (768x1024)",
        "3:4 Flagship (1024x1280)",
        "9:16 Reels (704x1216)",
        "16:9 Cinema (1280x704)",
        "1:1 Square (896x896)",
        "16:9 Ingredients (1536x896)",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "aspect_preset": (cls.PRESETS, {"default": "3:4 Portrait (768x1024)"}),
                "target_megapixels": ("FLOAT", {"default": 1.0, "min": 0.30, "max": 2.00, "step": 0.02}),
                "duration_sec": ("INT", {"default": 5, "min": 1, "max": 20, "step": 1}),
                "fps": ("INT", {"default": 24, "min": 12, "max": 60, "step": 1}),
                "use_duration_predictor": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "image": ("IMAGE",),
                "predicted_frames": ("INT", {"default": 0, "min": 0, "max": 1000, "forceInput": True}),
            },
        }

    RETURN_TYPES = ("INT", "INT", "INT", "INT", "INT", "FLOAT", "FLOAT")
    RETURN_NAMES = (
        "s1_width",
        "s1_height",
        "s2_width",
        "s2_height",
        "frame_count",
        "duration_float",
        "frame_rate_float",
    )
    FUNCTION = "compute"
    CATEGORY = CATEGORY

    def compute(
        self,
        aspect_preset: str,
        target_megapixels: float = 1.0,
        duration_sec: int = 5,
        fps: int = 24,
        use_duration_predictor: bool = False,
        image=None,
        predicted_frames: int = 0,
    ):
        preset_map = {
            "3:4 Portrait (768x1024)": (768, 1024),
            "3:4 Flagship (1024x1280)": (1024, 1280),
            "9:16 Reels (704x1216)": (704, 1216),
            "16:9 Cinema (1280x704)": (1280, 704),
            "1:1 Square (896x896)": (896, 896),
            "16:9 Ingredients (1536x896)": (1536, 896),
        }

        if aspect_preset == "Auto from Image" and image is not None and hasattr(image, "shape") and len(image.shape) >= 3:
            src_h = int(image.shape[1])
            src_w = int(image.shape[2])
            total_px = float(target_megapixels) * 1024.0 * 1024.0
            scale = math.sqrt(total_px / float(max(1, src_w * src_h)))
            s2_w = _align_to(src_w * scale, step=64, mode="round")
            s2_h = _align_to(src_h * scale, step=64, mode="round")
        elif aspect_preset in preset_map:
            bw, bh = preset_map[aspect_preset]
            s2_w = _align_to(bw, step=64, mode="round")
            s2_h = _align_to(bh, step=64, mode="round")
        else:
            s2_w, s2_h = 768, 1024

        s1_w = max(64, s2_w // 2)
        s1_h = max(64, s2_h // 2)

        safe_fps = max(12, int(fps))
        if use_duration_predictor and predicted_frames and int(predicted_frames) >= 9:
            frame_count = _snap_ltx_frames(int(predicted_frames))
        else:
            frame_count = _snap_ltx_frames_from_sec(duration_sec, fps=safe_fps)

        exact_dur = round(float(frame_count) / float(safe_fps), 3)
        return (s1_w, s1_h, s2_w, s2_h, frame_count, exact_dur, float(safe_fps))


class LTX25StudioPresetDeck:
    """1-Click 5-mode sigma/CRF/sampler deck with full pro manual override."""

    P_FAST = "1: Balanced Fast (S2 3st · CRF 18)"
    P_CINEMA = "2: Cinema & Dialogue (S2 8st Smooth · CRF 18)"
    P_CRISP = "3: Crisp Detail (S2 6st Sharp · CRF 14)"
    P_ACTION = "4: Action & Motion (S2 8st Balanced · CRF 18)"
    P_CUSTOM = "5: Pro Custom / Dev (Full Manual)"

    SAMPLERS = ["euler", "euler_ancestral", "heun", "res_multistep", "dpmpp_2m", "dpmpp_2m_sde", "lcm", "uni_pc"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "preset": (
                    [cls.P_FAST, cls.P_CINEMA, cls.P_CRISP, cls.P_ACTION, cls.P_CUSTOM],
                    {"default": cls.P_FAST},
                ),
                "custom_s1_sampler": (cls.SAMPLERS, {"default": "euler_ancestral"}),
                "custom_s2_sampler": (cls.SAMPLERS, {"default": "euler_ancestral"}),
                "custom_s1_sigmas": ("STRING", {"default": SIGMAS_S1_OFFICIAL, "multiline": False}),
                "custom_s2_sigmas": ("STRING", {"default": SIGMAS_S2_FAST_3ST, "multiline": False}),
                "custom_video_cfg": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 20.0, "step": 0.1}),
                "custom_audio_cfg": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 20.0, "step": 0.1}),
                "custom_img_strength_s1": ("FLOAT", {"default": 0.7, "min": 0.0, "max": 1.0, "step": 0.05}),
                "custom_img_strength_s2": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.05}),
                "custom_crf": ("INT", {"default": 18, "min": 0, "max": 45, "step": 1}),
            }
        }

    RETURN_TYPES = (ANY, ANY, "STRING", "STRING", "FLOAT", "FLOAT", "FLOAT", "FLOAT", "INT", "STRING")
    RETURN_NAMES = (
        "s1_sampler",
        "s2_sampler",
        "s1_sigmas",
        "s2_sigmas",
        "video_cfg",
        "audio_cfg",
        "img_strength_s1",
        "img_strength_s2",
        "img_compression",
        "summary",
    )
    FUNCTION = "select"
    CATEGORY = CATEGORY

    def select(
        self,
        preset: str,
        custom_s1_sampler: str = "euler_ancestral",
        custom_s2_sampler: str = "euler_ancestral",
        custom_s1_sigmas: str = SIGMAS_S1_OFFICIAL,
        custom_s2_sigmas: str = SIGMAS_S2_FAST_3ST,
        custom_video_cfg: float = 1.0,
        custom_audio_cfg: float = 1.0,
        custom_img_strength_s1: float = 0.7,
        custom_img_strength_s2: float = 1.0,
        custom_crf: int = 18,
    ):
        p = str(preset or "")
        if p.startswith("1:"):
            return ("euler_ancestral", "euler_ancestral", SIGMAS_S1_OFFICIAL, SIGMAS_S2_FAST_3ST, 1.0, 1.0, 0.7, 1.0, 18, "Official 3st | euler_ancestral | CRF 18")
        if p.startswith("2:"):
            return ("euler", "euler", SIGMAS_S1_OFFICIAL, SIGMAS_S2_CINEMA_8ST, 1.0, 1.0, 0.7, 1.0, 18, "Cinema & Dialogue 8st | euler | CRF 18")
        if p.startswith("3:"):
            return ("euler", "euler", SIGMAS_S1_OFFICIAL, SIGMAS_S2_CRISP_6ST, 1.0, 1.0, 0.7, 1.0, 14, "Crisp Detail 6st | euler | CRF 14")
        if p.startswith("4:"):
            return ("euler", "euler", SIGMAS_S1_OFFICIAL, SIGMAS_S2_ACTION_8ST, 1.0, 1.0, 0.7, 1.0, 18, "Action & Motion 8st | euler | CRF 18")
        crf = max(0, min(45, int(custom_crf)))
        return (
            str(custom_s1_sampler or "euler"),
            str(custom_s2_sampler or "euler"),
            str(custom_s1_sigmas or SIGMAS_S1_OFFICIAL),
            str(custom_s2_sigmas or SIGMAS_S2_CINEMA_8ST),
            float(custom_video_cfg),
            float(custom_audio_cfg),
            float(custom_img_strength_s1),
            float(custom_img_strength_s2),
            crf,
            f"Pro {custom_s1_sampler}/{custom_s2_sampler} | CFG {custom_video_cfg:.1f}/{custom_audio_cfg:.1f} | CRF {crf}",
        )


class LTX25StudioKeyframePrep:
    """Prepares safe keyframes + bypass flag across all 7 LTX-2.5 studio modes."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (LTX_MODES, {"default": LTX_MODES[1]}),
            },
            "optional": {
                "start_image": ("IMAGE",),
                "mid_image": ("IMAGE",),
                "end_image": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "IMAGE", "BOOLEAN", "IMAGE", "STRING")
    RETURN_NAMES = ("first_frame", "mid_frame", "last_frame", "bypass_i2v", "face_ref_image", "active_mode")
    FUNCTION = "prep"
    CATEGORY = CATEGORY

    def prep(self, mode: str, start_image=None, mid_image=None, end_image=None):
        m = str(mode or "")
        is_t2v = m.startswith("1:")
        is_ing = m.startswith("7:")
        dummy = torch.zeros((1, 64, 64, 3), dtype=torch.float32)

        if is_ing:
            face_ref = start_image[:1] if start_image is not None else None
            return (dummy, None, None, True, face_ref, m)

        if is_t2v or start_image is None:
            first = dummy
            bypass_i2v = True
            face_ref = None
        else:
            first = start_image[:1]
            bypass_i2v = False
            face_ref = first

        if m.startswith("4:") and not bypass_i2v:
            last = first
            mid = None
        elif m.startswith("3:"):
            last = end_image[:1] if end_image is not None else None
            mid = None
        elif m.startswith("6:"):
            mid = mid_image[:1] if mid_image is not None else None
            last = end_image[:1] if end_image is not None else None
        else:
            mid = None
            last = None

        return (first, mid, last, bypass_i2v, face_ref, m)


class LTX25StudioGuideBuilder:
    """Applies optional LTXVAddGuide constraints for FLF, Loop, Multi-Keyframe, Ingredients, and V2V Control modes."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "positive": ("CONDITIONING",),
                "negative": ("CONDITIONING",),
                "vae": ("VAE",),
                "latent": ("LATENT",),
                "mode": (LTX_MODES, {"default": LTX_MODES[1]}),
                "guide_strength": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 2.0, "step": 0.05}),
                "mid_frame_ratio": ("FLOAT", {"default": 0.5, "min": 0.1, "max": 0.9, "step": 0.05}),
            },
            "optional": {
                "mid_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "ingredient_sheet": ("IMAGE",),
                "iclora_downscale_factor": ("INT", {"default": 1, "min": 1, "max": 8, "step": 1}),
                "v2v_control_frames": ("IMAGE",),
                "v2v_strength": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 2.0, "step": 0.05}),
                "mode_override": ("STRING", {"default": "", "forceInput": True}),
            },
        }

    RETURN_TYPES = ("CONDITIONING", "CONDITIONING", "LATENT", "STRING")
    RETURN_NAMES = ("positive", "negative", "latent", "guide_info")
    FUNCTION = "apply_guides"
    CATEGORY = CATEGORY

    @staticmethod
    def _unpack_output(res):
        if hasattr(res, "result"):
            return res.result
        return res

    @staticmethod
    def _fit_video_tensor(frames: torch.Tensor, target_t: int, target_h: int, target_w: int) -> torch.Tensor:
        """Fit [B,H,W,C] image batch to target frame count (8k+1) and spatial size."""
        n = int(frames.shape[0])
        if n <= 0:
            return frames
        if n < target_t:
            pad = frames[-1:].repeat(target_t - n, 1, 1, 1)
            seq = torch.cat([frames, pad], dim=0)
        elif n > target_t:
            seq = frames[:target_t]
        else:
            seq = frames
        if int(seq.shape[1]) != target_h or int(seq.shape[2]) != target_w:
            seq_bchw = seq.permute(0, 3, 1, 2).contiguous()
            seq_bchw = torch.nn.functional.interpolate(
                seq_bchw, size=(target_h, target_w), mode="bilinear", align_corners=False
            )
            seq = seq_bchw.permute(0, 2, 3, 1).contiguous()
        return seq.clamp(0.0, 1.0)

    def apply_guides(
        self,
        positive,
        negative,
        vae,
        latent,
        mode: str,
        guide_strength: float = 0.85,
        mid_frame_ratio: float = 0.5,
        mid_frame=None,
        last_frame=None,
        ingredient_sheet=None,
        iclora_downscale_factor: int = 1,
        v2v_control_frames=None,
        v2v_strength: float = 0.85,
        mode_override=None,
    ):
        m = _eff_mode(mode, mode_override)
        if not (m.startswith("3:") or m.startswith("4:") or m.startswith("6:") or m.startswith("7:") or m.startswith("8:")):
            return (positive, negative, latent, "No extra keyframe guides")

        applied: list[str] = []
        pos, neg, lat = positive, negative, latent

        try:
            from comfy_extras.nodes_lt import LTXVAddGuide  # type: ignore
        except Exception as exc:
            LOGGER.warning("[LTX25StudioGuideBuilder] LTXVAddGuide unavailable: %s", exc)
            return (pos, neg, lat, f"Guide skipped: {exc}")

        if m.startswith("8:"):
            if v2v_control_frames is None or int(v2v_control_frames.shape[0]) == 0:
                return (pos, neg, lat, "V2V mode: no control video connected")
            t_lat = int(lat["samples"].shape[2])
            h_lat = int(lat["samples"].shape[3])
            w_lat = int(lat["samples"].shape[4])
            total_frames = max(9, (t_lat - 1) * 8 + 1)
            target_h = max(64, h_lat * 32)
            target_w = max(64, w_lat * 32)
            fitted = self._fit_video_tensor(v2v_control_frames, total_frames, target_h, target_w)
            out = self._unpack_output(
                LTXVAddGuide.execute(
                    pos,
                    neg,
                    vae,
                    lat,
                    fitted,
                    frame_idx=0,
                    strength=float(v2v_strength),
                )
            )
            info = f"V2V Control Guide ({total_frames}f @ {target_w}x{target_h}, s={v2v_strength:.2f})"
            LOGGER.info("[LTX25StudioGuideBuilder] %s", info)
            return (out[0], out[1], out[2], info)

        if m.startswith("7:"):
            if ingredient_sheet is None:
                return (pos, neg, lat, "Ingredients mode: no sheet connected")
            t_lat = int(lat["samples"].shape[2])
            total_frames = max(9, (t_lat - 1) * 8 + 1)
            rep = ingredient_sheet[:1].repeat(total_frames, 1, 1, 1)
            ds = max(1, int(iclora_downscale_factor or 1))
            out = self._unpack_output(
                LTXVAddGuide.execute(
                    pos,
                    neg,
                    vae,
                    lat,
                    rep,
                    frame_idx=0,
                    strength=1.0,
                    iclora_parameters={"reference_downscale_factor": ds},
                )
            )
            info = f"Ingredients IC-LoRA ({total_frames}f, ds={ds})"
            LOGGER.info("[LTX25StudioGuideBuilder] %s", info)
            return (out[0], out[1], out[2], info)

        if m.startswith("6:") and mid_frame is not None:
            t_lat = int(lat["samples"].shape[2])
            total_frames = max(9, (t_lat - 1) * 8 + 1)
            mid_idx = max(8, (int(round(total_frames * float(mid_frame_ratio))) // 8) * 8)
            mid_idx = min(mid_idx, max(8, total_frames - 9))
            out = self._unpack_output(
                LTXVAddGuide.execute(pos, neg, vae, lat, mid_frame[:1], frame_idx=mid_idx, strength=float(guide_strength))
            )
            pos, neg, lat = out[0], out[1], out[2]
            applied.append(f"mid@{mid_idx}")

        if last_frame is not None:
            out = self._unpack_output(
                LTXVAddGuide.execute(pos, neg, vae, lat, last_frame[:1], frame_idx=-1, strength=float(guide_strength))
            )
            pos, neg, lat = out[0], out[1], out[2]
            applied.append("end@-1")

        info = "Guides: " + ", ".join(applied) if applied else "No guide images provided"
        return (pos, neg, lat, info)


class LTX25StudioAudioLatentRouter:
    """Lazy router switching between empty generated audio latent and A2V voice-locked latent."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (LTX_MODES, {"default": LTX_MODES[1]}),
                "a2v_lock_strength": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.05}),
            },
            "optional": {
                "empty_audio_latent": ("LATENT", {"lazy": True}),
                "a2v_audio_latent": ("LATENT", {"lazy": True}),
                "mode_override": ("STRING", {"default": "", "forceInput": True}),
            },
        }

    RETURN_TYPES = ("LATENT", "STRING")
    RETURN_NAMES = ("audio_latent", "audio_latent_info")
    FUNCTION = "route"
    CATEGORY = CATEGORY

    def check_lazy_status(self, mode, mode_override=None, **kwargs):
        need = []
        if kwargs.get("empty_audio_latent") is None:
            need.append("empty_audio_latent")
        if _eff_mode(mode, mode_override).startswith("5:") and kwargs.get("a2v_audio_latent") is None:
            need.append("a2v_audio_latent")
        return need

    def route(self, mode: str, a2v_lock_strength: float = 1.0, empty_audio_latent=None, a2v_audio_latent=None, mode_override=None):
        if empty_audio_latent is None:
            raise ValueError("[LTX25StudioAudioLatentRouter] empty_audio_latent is required.")

        if not _eff_mode(mode, mode_override).startswith("5:") or a2v_audio_latent is None:
            return (empty_audio_latent, "Generated Native Audio (48kHz)")

        ref_s = empty_audio_latent["samples"]
        enc_s = a2v_audio_latent["samples"].clone()
        target_t = int(ref_s.shape[2])
        cur_t = int(enc_s.shape[2])

        # Fit encoded audio latent length to target video's audio latent length along temporal axis (dim=2)
        if enc_s.ndim == ref_s.ndim:
            if cur_t > target_t:
                fitted = enc_s[:, :, :target_t].contiguous()
                valid_t = target_t
            elif cur_t < target_t:
                pad_shape = list(enc_s.shape)
                pad_shape[2] = target_t - cur_t
                pad = torch.zeros(pad_shape, dtype=enc_s.dtype, device=enc_s.device)
                fitted = torch.cat([enc_s, pad], dim=2)
                valid_t = cur_t
            else:
                fitted = enc_s
                valid_t = target_t
        else:
            fitted = enc_s
            valid_t = cur_t

        mask = torch.ones_like(fitted, dtype=torch.float32)
        lock_noise = max(0.0, 1.0 - float(a2v_lock_strength))
        mask[:, :, :valid_t] = lock_noise

        out = dict(empty_audio_latent)
        out["samples"] = fitted.to(dtype=ref_s.dtype)
        out["noise_mask"] = mask
        return (out, f"A2V Voice-Locked ({valid_t}/{target_t} steps, lock={a2v_lock_strength:.2f})")


class LTX25StudioAccelRouter:
    """Lazy 4-way model-patch router: Balanced (sol-attn), Pure Clean (ChunkFFN), NAG Pro, or Pure Native."""

    A_BALANCED = "1: Balanced (ChunkFFN + sol-attn)"
    A_CLEAN = "2: Pure Clean (ChunkFFN · Max Speech)"
    A_NAG = "3: NAG Pro (+LTX2_NAG Negative)"
    A_PURE = "4: Pure Native (No Patches)"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "accel_mode": ([cls.A_BALANCED, cls.A_CLEAN, cls.A_NAG, cls.A_PURE], {"default": cls.A_CLEAN}),
            },
            "optional": {
                "balanced_model": ("MODEL", {"lazy": True}),
                "clean_model": ("MODEL", {"lazy": True}),
                "nag_model": ("MODEL", {"lazy": True}),
                "base_model": ("MODEL", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("MODEL", "STRING")
    RETURN_NAMES = ("model", "active_accel")
    FUNCTION = "route"
    CATEGORY = CATEGORY

    @staticmethod
    def _pick(accel_mode: str) -> str:
        s = str(accel_mode or "")
        if s.startswith("2:") or "clean" in s.lower():
            return "clean"
        if s.startswith("3:") or "nag" in s.lower():
            return "nag"
        if s.startswith("4:") or "pure native" in s.lower():
            return "base"
        return "balanced"

    def check_lazy_status(self, accel_mode, **kwargs):
        key = {
            "balanced": "balanced_model",
            "clean": "clean_model",
            "nag": "nag_model",
            "base": "base_model",
        }[self._pick(accel_mode)]
        return [key] if kwargs.get(key) is None else []

    def route(self, accel_mode, balanced_model=None, clean_model=None, nag_model=None, base_model=None):
        pick = self._pick(accel_mode)
        if pick == "clean" and clean_model is not None:
            return (clean_model, "Pure Clean (ChunkFFN · Max Speech)")
        if pick == "nag" and nag_model is not None:
            return (nag_model, "NAG Pro (+LTX2_NAG Negative)")
        if pick == "base" and base_model is not None:
            return (base_model, "Pure Native (No Patches)")
        if balanced_model is not None:
            return (balanced_model, "Balanced (ChunkFFN + sol-attn)")
        for fb in (clean_model, base_model, nag_model):
            if fb is not None:
                return (fb, "Fallback Model")
        raise ValueError("[LTX25StudioAccelRouter] No model input connected.")


class LTX25StudioStageRouter:
    """Lazy 3-way stage selector: Stage 1 Fast / Stage 2 (2x Spatial) / Stage 2+ (2x Spatial+Temporal 48fps)."""

    S_FAST = "1: Stage 1 Fast (Base 1x)"
    S_SPATIAL = "2: Stage 2 Crisp (2x Spatial)"
    S_ULTRA = "3: Stage 2+ Ultra (2x Spatial + 2x Temporal 48fps)"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "stage_mode": ([cls.S_FAST, cls.S_SPATIAL, cls.S_ULTRA], {"default": cls.S_SPATIAL}),
            },
            "optional": {
                "stage1_video": ("LATENT", {"lazy": True}),
                "stage1_audio": ("LATENT", {"lazy": True}),
                "stage2_video": ("LATENT", {"lazy": True}),
                "stage2_audio": ("LATENT", {"lazy": True}),
                "stage2_temporal_video": ("LATENT", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("LATENT", "LATENT", "INT", "STRING")
    RETURN_NAMES = ("video_latent", "audio_latent", "target_fps", "active_stage")
    FUNCTION = "route"
    CATEGORY = CATEGORY

    def check_lazy_status(self, stage_mode, **kwargs):
        s = str(stage_mode or "")
        if s.startswith("1:"):
            need = ("stage1_video", "stage1_audio")
        elif s.startswith("3:"):
            need = ("stage2_temporal_video", "stage2_audio")
        else:
            need = ("stage2_video", "stage2_audio")
        return [k for k in need if kwargs.get(k) is None]

    def route(
        self,
        stage_mode: str,
        stage1_video=None,
        stage1_audio=None,
        stage2_video=None,
        stage2_audio=None,
        stage2_temporal_video=None,
    ):
        s = str(stage_mode or "")
        if s.startswith("1:"):
            if stage1_video is None or stage1_audio is None:
                raise ValueError("[LTX25StudioStageRouter] Stage 1 requires stage1_video & stage1_audio.")
            return (stage1_video, stage1_audio, 24, "Stage 1: Base 1x (24fps)")
        if s.startswith("3:"):
            if stage2_temporal_video is None or stage2_audio is None:
                raise ValueError("[LTX25StudioStageRouter] Stage 2+ Ultra requires stage2_temporal_video & stage2_audio.")
            return (stage2_temporal_video, stage2_audio, 48, "Stage 2+ Ultra: 2x Spatial + 2x Temporal (48fps)")
        if stage2_video is None or stage2_audio is None:
            raise ValueError("[LTX25StudioStageRouter] Stage 2 requires stage2_video & stage2_audio.")
        return (stage2_video, stage2_audio, 24, "Stage 2: 2x Spatial (24fps)")


class LTX25StudioTemporalDeflicker:
    """Fast 2-step anti-flicker engine targeting DiffVAE 4-frame pulses & temporal exposure drift."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "enabled": ("BOOLEAN", {"default": True}),
                "luma_strength": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 1.0, "step": 0.05}),
                "window_sigma": ("FLOAT", {"default": 3.0, "min": 0.5, "max": 8.0, "step": 0.25}),
                "pulse_suppression": ("FLOAT", {"default": 0.35, "min": 0.0, "max": 0.8, "step": 0.05}),
                "motion_threshold": ("FLOAT", {"default": 0.04, "min": 0.005, "max": 0.20, "step": 0.005}),
                "grid_size": ("INT", {"default": 4, "min": 1, "max": 8, "step": 1}),
            }
        }

    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("images", "deflicker_report")
    FUNCTION = "deflicker"
    CATEGORY = CATEGORY

    @staticmethod
    def _luma_stats(frames_f32: torch.Tensor) -> tuple[float, float]:
        y_mean = (
            0.2126 * frames_f32[..., 0] + 0.7152 * frames_f32[..., 1] + 0.0722 * frames_f32[..., 2]
        ).mean(dim=(1, 2))
        luma_range = float((y_mean.max() - y_mean.min()).item()) * 255.0
        if y_mean.shape[0] >= 3:
            d2_max = float((y_mean[2:] - 2.0 * y_mean[1:-1] + y_mean[:-2]).abs().max().item()) * 255.0
        else:
            d2_max = 0.0
        return luma_range, d2_max

    def deflicker(
        self,
        images: torch.Tensor,
        enabled: bool = True,
        luma_strength: float = 0.85,
        window_sigma: float = 3.0,
        pulse_suppression: float = 0.35,
        motion_threshold: float = 0.04,
        grid_size: int = 4,
    ):
        t = int(images.shape[0])
        if not enabled or t < 3:
            return (images, "Deflicker OFF")

        t0 = time.perf_counter()
        x = images[..., :3].to(dtype=torch.float32)
        h, w = int(x.shape[1]), int(x.shape[2])
        before_range, before_d2 = self._luma_stats(x)

        out = x.clone()

        # Step 1: Spatially-aware multiplicative Rec.709 luminance stabilization
        if float(luma_strength) > 0.0:
            g = max(1, min(8, int(grid_size)))
            y = 0.2126 * out[..., 0] + 0.7152 * out[..., 1] + 0.0722 * out[..., 2]  # [T, H, W]
            y_grid = torch.nn.functional.adaptive_avg_pool2d(y.unsqueeze(1), (g, g)).squeeze(1)  # [T, g, g]

            # 1D Gaussian temporal filter across T (edge-padded)
            sigma = max(0.5, float(window_sigma))
            rad = max(1, min(t - 1, int(math.ceil(3.0 * sigma))))
            coords = torch.arange(-rad, rad + 1, dtype=torch.float32, device=out.device)
            kernel = torch.exp(-0.5 * (coords / sigma) ** 2)
            kernel = (kernel / kernel.sum()).view(1, 1, -1)

            yg_seq = y_grid.reshape(t, g * g).transpose(0, 1).unsqueeze(1)  # [g*g, 1, T]
            yg_pad = torch.nn.functional.pad(yg_seq, (rad, rad), mode="replicate")
            yg_smooth = torch.nn.functional.conv1d(yg_pad, kernel).squeeze(1).transpose(0, 1).reshape(t, g, g)

            ratio = (yg_smooth / (y_grid + 1e-4)).clamp(0.88, 1.12)
            gain_grid = 1.0 + float(luma_strength) * (ratio - 1.0)
            gain_full = torch.nn.functional.interpolate(
                gain_grid.unsqueeze(1), size=(h, w), mode="bilinear", align_corners=False
            ).squeeze(1)  # [T, H, W]
            out = (out * gain_full.unsqueeze(-1)).clamp(0.0, 1.0)

        # Step 2: Motion-adaptive 4-frame pulse suppression (preserves moving hair/lips/eyes)
        ps = float(pulse_suppression)
        mt = max(1e-3, float(motion_threshold))
        if ps > 0.0 and t >= 3:
            avg_neighbors = 0.5 * (out[:-2] + out[2:])
            motion = (out[2:] - out[:-2]).abs().mean(dim=-1, keepdim=True)
            w_static = (1.0 - motion / mt).clamp(0.0, 1.0)
            w = ps * w_static
            out[1:-1] = (out[1:-1] * (1.0 - w) + avg_neighbors * w).clamp(0.0, 1.0)

        after_range, after_d2 = self._luma_stats(out)
        if images.shape[-1] > 3:
            out = torch.cat([out, images[..., 3:].to(dtype=torch.float32, device=out.device)], dim=-1)

        report = (
            f"Deflicker OK ({time.perf_counter()-t0:.2f}s) | "
            f"luma_range {before_range:.2f}->{after_range:.2f} | "
            f"max_d2 {before_d2:.3f}->{after_d2:.3f}"
        )
        LOGGER.info("[LTX25StudioTemporalDeflicker] %s", report)
        return (out.to(dtype=images.dtype), report)


class LTX25StudioAudioMaster:
    """Lazy 5-mode 48kHz stereo audio master matching LTX-2.5 native AudioVAE."""

    MODE_NATIVE = "1: LTX-2.5 Native Stereo (48kHz)"
    MODE_AI_BGM = "2: AI BGM Only (ACE-Step 1.5)"
    MODE_MIX = "3: Mix (LTX Native + BGM/Ext)"
    MODE_EXT = "4: External / A2V Audio Only"
    MODE_SILENT = "5: Silent (Off)"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "audio_mode": (
                    [cls.MODE_NATIVE, cls.MODE_AI_BGM, cls.MODE_MIX, cls.MODE_EXT, cls.MODE_SILENT],
                    {"default": cls.MODE_NATIVE},
                ),
                "target_duration_sec": ("FLOAT", {"default": 5.04, "min": 0.5, "max": 120.0, "step": 0.1}),
                "native_gain_db": ("FLOAT", {"default": 0.0, "min": -24.0, "max": 12.0, "step": 0.5}),
                "bgm_gain_db": ("FLOAT", {"default": -10.0, "min": -30.0, "max": 12.0, "step": 0.5}),
                "fade_out_sec": ("FLOAT", {"default": 0.25, "min": 0.0, "max": 3.0, "step": 0.05}),
                "auto_normalize": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "ltx_native_audio": ("AUDIO", {"lazy": True}),
                "ai_bgm_audio": ("AUDIO", {"lazy": True}),
                "external_audio": ("AUDIO", {"lazy": True}),
                "a2v_input_audio": ("AUDIO", {"lazy": True}),
            },
        }

    RETURN_TYPES = ("AUDIO", "STRING")
    RETURN_NAMES = ("audio", "audio_info")
    FUNCTION = "master"
    CATEGORY = CATEGORY

    def check_lazy_status(self, audio_mode, **kwargs):
        m = str(audio_mode or "")
        if m.startswith("1:"):
            return ["ltx_native_audio"] if ("ltx_native_audio" in kwargs and kwargs.get("ltx_native_audio") is None) else []
        if m.startswith("2:"):
            return ["ai_bgm_audio"] if ("ai_bgm_audio" in kwargs and kwargs.get("ai_bgm_audio") is None) else []
        if m.startswith("3:"):
            needed = []
            if "ltx_native_audio" in kwargs and kwargs.get("ltx_native_audio") is None:
                needed.append("ltx_native_audio")
            if kwargs.get("ai_bgm_audio") is None and kwargs.get("external_audio") is None and kwargs.get("a2v_input_audio") is None:
                for cand in ("ai_bgm_audio", "external_audio", "a2v_input_audio"):
                    if cand in kwargs:
                        needed.append(cand)
                        break
            return needed
        if m.startswith("4:"):
            if kwargs.get("external_audio") is None and kwargs.get("a2v_input_audio") is None:
                if "external_audio" in kwargs:
                    return ["external_audio"]
                if "a2v_input_audio" in kwargs:
                    return ["a2v_input_audio"]
            return []
        return []

    @staticmethod
    def _fit_length(wf: torch.Tensor, target_samples: int, sr: int, pick_active: bool = False) -> torch.Tensor:
        cur = int(wf.shape[-1])
        if cur > target_samples:
            if pick_active:
                stride = max(1, sr // 4)
                mono_sq = wf[0].pow(2).mean(dim=0)
                best_start, best_e = 0, -1.0
                for start in range(0, cur - target_samples + 1, stride):
                    e = float(mono_sq[start : start + target_samples].mean().item())
                    if e > best_e:
                        best_e = e
                        best_start = start
                out = wf[..., best_start : start + target_samples].clone() if False else wf[..., best_start : best_start + target_samples].clone()
                if best_start > 0:
                    fi = min(max(2, int(round(0.08 * sr))), target_samples)
                    t = torch.linspace(0.0, 1.0, steps=fi, device=out.device, dtype=torch.float32)
                    out[..., :fi] *= 0.5 * (1.0 - torch.cos(torch.pi * t))
                return out
            return wf[..., :target_samples].clone()
        if cur < target_samples:
            pad = torch.zeros((wf.shape[0], wf.shape[1], target_samples - cur), device=wf.device, dtype=wf.dtype)
            return torch.cat([wf, pad], dim=-1)
        return wf.clone()

    @staticmethod
    def _normalize_peak(wf: torch.Tensor, target_db: float = -1.5, gate_peak: float = 0.03, max_boost_db: float = 6.0) -> torch.Tensor:
        """Safe noise-gated normalization: never amplifies quiet room-tone/silence floors."""
        peak = float(wf.abs().max().item())
        if peak < float(gate_peak):
            return wf
        target_lin = 10.0 ** (target_db / 20.0)
        max_lin = 10.0 ** (float(max_boost_db) / 20.0)
        gain = min(target_lin / peak, max_lin)
        return wf * gain

    @staticmethod
    def _soft_limit(wf: torch.Tensor, knee: float = 0.95) -> torch.Tensor:
        if float(wf.abs().max().item()) <= 0.92:
            return wf
        return knee * torch.tanh(wf / knee)

    def master(
        self,
        audio_mode: str,
        target_duration_sec: float = 5.04,
        native_gain_db: float = 0.0,
        bgm_gain_db: float = -10.0,
        fade_out_sec: float = 0.25,
        auto_normalize: bool = False,
        ltx_native_audio=None,
        ai_bgm_audio=None,
        external_audio=None,
        a2v_input_audio=None,
    ):
        sr = 48000
        m = str(audio_mode or "")
        if m.startswith("5:"):
            return (None, "Silent (no audio)")

        target_samples = max(1, int(round(float(target_duration_sec) * sr)))
        native_gain = 10.0 ** (float(native_gain_db) / 20.0)
        bgm_gain = 10.0 ** (float(bgm_gain_db) / 20.0)

        native_wf = _ensure_stereo_bcl(ltx_native_audio, sr)
        bgm_wf = _ensure_stereo_bcl(ai_bgm_audio, sr)
        ext_wf = _ensure_stereo_bcl(external_audio, sr)
        a2v_wf = _ensure_stereo_bcl(a2v_input_audio, sr)

        mix = None
        label = "Silent"
        if m.startswith("1:") and native_wf is not None:
            mix = self._fit_length(native_wf, target_samples, sr) * native_gain
            label = "LTX-2.5 Native 48kHz"
        elif m.startswith("2:") and bgm_wf is not None:
            seg = self._fit_length(bgm_wf, target_samples, sr, pick_active=True)
            if auto_normalize:
                seg = self._normalize_peak(seg, -1.5)
            mix = seg * bgm_gain
            label = "AI BGM (ACE-Step 1.5)"
        elif m.startswith("4:"):
            src = ext_wf if ext_wf is not None else a2v_wf
            if src is not None:
                mix = self._fit_length(src, target_samples, sr) * (native_gain if ext_wf is None else bgm_gain)
                label = "External Audio" if ext_wf is not None else "A2V Voice Audio"
        elif m.startswith("3:"):
            parts = []
            tags = []
            if native_wf is not None:
                parts.append(self._fit_length(native_wf, target_samples, sr) * native_gain)
                tags.append("Native")
            music_src = ext_wf if ext_wf is not None else (bgm_wf if bgm_wf is not None else a2v_wf)
            if music_src is not None:
                seg = self._fit_length(music_src, target_samples, sr, pick_active=(ext_wf is None and bgm_wf is not None))
                if auto_normalize:
                    seg = self._normalize_peak(seg, -1.5)
                parts.append(seg * bgm_gain)
                tags.append("Ext" if ext_wf is not None else ("BGM" if bgm_wf is not None else "A2V"))
            if parts:
                mix = sum(parts)
                label = "Mix (" + " + ".join(tags) + ")"

        if mix is None:
            return (None, "Silent fallback (input missing)")

        if auto_normalize:
            mix = self._normalize_peak(mix, -1.5)

        fade_samples = min(max(0, int(round(float(fade_out_sec) * sr))), mix.shape[-1])
        if fade_samples >= 2:
            t = torch.linspace(0.0, 1.0, steps=fade_samples, device=mix.device, dtype=torch.float32)
            mix[..., -fade_samples:] *= 0.5 * (1.0 + torch.cos(torch.pi * t))

        mix = self._soft_limit(mix, 0.95).clamp(-1.0, 1.0)
        return ({"waveform": mix, "sample_rate": sr}, f"{label} | {mix.shape[-1]/sr:.2f}s @ {sr}Hz")


class LTX25StudioSmartFaceBlend:
    """Fades swapped faces smoothly back to original frames on head turns, blinks, or occlusion."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "swapped_images": ("IMAGE",),
                "enabled": ("BOOLEAN", {"default": True}),
                "max_yaw": ("FLOAT", {"default": 38.0, "min": 15.0, "max": 75.0, "step": 1.0}),
                "max_pitch": ("FLOAT", {"default": 38.0, "min": 15.0, "max": 75.0, "step": 1.0}),
                "max_roll": ("FLOAT", {"default": 85.0, "min": 30.0, "max": 120.0, "step": 5.0}),
                "blink_ear_min": ("FLOAT", {"default": 0.21, "min": 0.10, "max": 0.30, "step": 0.01}),
                "min_det_score": ("FLOAT", {"default": 0.68, "min": 0.30, "max": 0.95, "step": 0.02}),
                "temporal_smooth": ("FLOAT", {"default": 1.5, "min": 0.0, "max": 5.0, "step": 0.25}),
            },
            "optional": {
                "original_images": ("IMAGE",),
            },
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("image",)
    FUNCTION = "blend"
    CATEGORY = CATEGORY

    @staticmethod
    def _resolve_insightface_root() -> str | None:
        try:
            import folder_paths  # type: ignore

            candidate = os.path.join(folder_paths.models_dir, "insightface")
            if os.path.isdir(os.path.join(candidate, "models", "buffalo_l")):
                return candidate
        except Exception:
            pass
        return None

    def blend(
        self,
        swapped_images: torch.Tensor,
        enabled: bool,
        max_yaw: float,
        max_pitch: float,
        max_roll: float,
        blink_ear_min: float,
        min_det_score: float,
        temporal_smooth: float,
        original_images: torch.Tensor | None = None,
    ):
        if not enabled or original_images is None:
            return (swapped_images,)
        if tuple(swapped_images.shape) != tuple(original_images.shape):
            return (swapped_images,)
        swap_f = swapped_images.to(dtype=torch.float32)
        orig_f = original_images.to(device=swap_f.device, dtype=torch.float32)
        if float((swap_f - orig_f).abs().max().item()) < 1e-4:
            return (swapped_images,)
        root = self._resolve_insightface_root()
        if root is None:
            return (swapped_images,)
        try:
            import cv2
            import numpy as np
            from insightface.app import FaceAnalysis
        except Exception:
            return (swapped_images,)

        app = None
        active_provider = "CPUExecutionProvider"
        t0 = time.perf_counter()
        try:
            for providers, ctx_id in _select_onnx_providers():
                try:
                    cand = FaceAnalysis(
                        name="buffalo_l",
                        root=root,
                        allowed_modules=["detection", "landmark_3d_68", "landmark_2d_106"],
                        providers=providers,
                    )
                    cand.prepare(ctx_id=ctx_id, det_size=(640, 640))
                    app = cand
                    active_provider = providers[0]
                    break
                except Exception:
                    continue
            if app is None:
                return (swapped_images,)

            orig_rgb_u8 = (orig_f[..., :3].detach().cpu().numpy().clip(0.0, 1.0) * 255.0).round().astype(np.uint8)
            n_frames = int(orig_rgb_u8.shape[0])
            yaw_low = max(5.0, float(max_yaw) - 18.0)
            pitch_low = max(5.0, float(max_pitch) - 18.0)
            roll_low = max(15.0, float(max_roll) - 20.0)
            ear_high = min(0.35, float(blink_ear_min) + 0.06)
            det_high = min(0.98, float(min_det_score) + 0.14)
            stride = 2 if (active_provider == "CPUExecutionProvider" and n_frames > 16) else 1
            sample_idxs = sorted(set(range(0, n_frames, stride)) | {n_frames - 1})
            sampled_alphas: list[float] = []
            for idx in sample_idxs:
                bgr = cv2.cvtColor(orig_rgb_u8[idx], cv2.COLOR_RGB2BGR)
                faces = app.get(bgr)
                if not faces:
                    sampled_alphas.append(0.0)
                    continue
                face = max(faces, key=lambda f: float(f.bbox[2] - f.bbox[0]) * float(f.bbox[3] - f.bbox[1]))
                pose = getattr(face, "pose", None)
                if pose is not None and len(pose) >= 3:
                    pitch, yaw, roll = float(pose[0]), float(pose[1]), float(pose[2])
                    w_yaw = 1.0 - _smoothstep(yaw_low, float(max_yaw), abs(yaw))
                    w_pitch = 1.0 - _smoothstep(pitch_low, float(max_pitch), abs(pitch))
                    w_roll = 1.0 - _smoothstep(roll_low, float(max_roll), abs(roll))
                else:
                    w_yaw = w_pitch = w_roll = 1.0
                lm106 = getattr(face, "landmark_2d_106", None)
                w_ear = _smoothstep(float(blink_ear_min), ear_high, _eye_aspect_ratio_106(lm106)) if (lm106 is not None and len(lm106) >= 97) else 1.0
                w_det = _smoothstep(float(min_det_score), det_high, float(getattr(face, "det_score", 1.0)))
                sampled_alphas.append(w_yaw * w_pitch * w_roll * w_ear * w_det)

            raw_alphas = np.interp(np.arange(n_frames), sample_idxs, sampled_alphas).tolist() if len(sample_idxs) < n_frames else sampled_alphas
            alphas = _gaussian_smooth_1d(raw_alphas, float(temporal_smooth))
            alpha_t = torch.tensor(alphas, dtype=torch.float32, device=swap_f.device).view(-1, 1, 1, 1)
            blended = torch.lerp(orig_f[..., :3], swap_f[..., :3], alpha_t).clamp(0.0, 1.0)
            out = torch.cat([blended, swap_f[..., 3:]], dim=-1) if swap_f.shape[-1] > 3 else blended
            LOGGER.info("[LTX25StudioSmartFaceBlend] %df via %s in %.2fs", n_frames, active_provider, time.perf_counter() - t0)
            return (out.to(dtype=swapped_images.dtype),)
        finally:
            if app is not None:
                del app
            gc.collect()


class LTX25StudioLoopSeamMaster:
    """Cosine crossfade seamless loop or ping-pong smoother for short-form reels."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "loop_mode": (["Off", "Crossfade Seam", "Ping-Pong Smooth"], {"default": "Off"}),
                "seam_frames": ("INT", {"default": 8, "min": 0, "max": 32, "step": 1}),
                "trim_tail_frames": ("INT", {"default": 0, "min": 0, "max": 24, "step": 1}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    FUNCTION = "process"
    CATEGORY = CATEGORY

    def process(self, images: torch.Tensor, loop_mode: str = "Off", seam_frames: int = 8, trim_tail_frames: int = 0):
        trim = max(0, int(trim_tail_frames))
        if loop_mode == "Off" and trim == 0:
            return (images,)
        out = images[:-trim] if (trim > 0 and images.shape[0] > trim + 4) else images
        n = int(out.shape[0])
        if loop_mode == "Crossfade Seam" and n >= 8:
            k = min(max(0, int(seam_frames)), n // 4)
            if k >= 2:
                head = out[:k].to(dtype=torch.float32)
                tail = out[-k:].to(dtype=torch.float32)
                idx = torch.linspace(0.0, 1.0, steps=k, device=out.device, dtype=torch.float32)
                w_head = (0.5 - 0.5 * torch.cos(torch.pi * idx)).view(k, 1, 1, 1)
                blended = (tail * (1.0 - w_head) + head * w_head).clamp(0.0, 1.0).to(dtype=out.dtype)
                out = torch.cat([blended, out[k:-k]], dim=0)
        elif loop_mode == "Ping-Pong Smooth" and n >= 3:
            out = torch.cat([out, torch.flip(out[1:-1], dims=[0])], dim=0)
        return (out,)


class LTX25StudioShotHandoff:
    """Saves last frame PNG + 48kHz stereo WAV tail + metadata JSON for multi-shot chaining."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE",),
                "enabled": ("BOOLEAN", {"default": False}),
                "shot_name": ("STRING", {"default": "ltx25_shot_01", "multiline": False}),
                "tail_audio_sec": ("FLOAT", {"default": 1.5, "min": 0.2, "max": 5.0, "step": 0.1}),
            },
            "optional": {
                "audio": ("AUDIO",),
            },
        }

    RETURN_TYPES = ("IMAGE", "IMAGE", "STRING")
    RETURN_NAMES = ("images", "last_frame", "handoff_json")
    FUNCTION = "handoff"
    CATEGORY = CATEGORY

    @staticmethod
    def _save_wav_tail(path: str, audio_dict: dict, tail_sec: float) -> bool:
        import numpy as np

        sr = 48000
        wf = _ensure_stereo_bcl(audio_dict, sr)
        if wf is None:
            return False
        keep = min(wf.shape[-1], max(1, int(round(float(tail_sec) * sr))))
        seg = wf[0, :, -keep:].detach().cpu().clamp(-1.0, 1.0).numpy()
        pcm = (seg.T * 32767.0).round().astype(np.int16)
        with wave.open(path, "wb") as wf_out:
            wf_out.setnchannels(2)
            wf_out.setsampwidth(2)
            wf_out.setframerate(sr)
            wf_out.writeframes(pcm.tobytes())
        return True

    def handoff(
        self,
        images: torch.Tensor,
        enabled: bool = False,
        shot_name: str = "ltx25_shot_01",
        tail_audio_sec: float = 1.5,
        audio=None,
    ):
        import numpy as np
        from PIL import Image

        last_frame = images[-1:]
        safe_name = _sanitize_shot_name(shot_name)
        meta = {
            "shot_name": safe_name,
            "frame_count": int(images.shape[0]),
            "width": int(images.shape[2]),
            "height": int(images.shape[1]),
            "audio_sample_rate": 48000,
            "saved": False,
            "audio_tail_saved": False,
        }
        if enabled:
            try:
                import folder_paths  # type: ignore

                out_dir = os.path.join(folder_paths.get_output_directory(), "shot_handoff")
            except Exception:
                out_dir = os.path.join(os.getcwd(), "output", "shot_handoff")
            os.makedirs(out_dir, exist_ok=True)
            img_path = os.path.join(out_dir, f"{safe_name}_last.png")
            wav_path = os.path.join(out_dir, f"{safe_name}_tail.wav")
            meta_path = os.path.join(out_dir, f"{safe_name}_meta.json")

            arr = (last_frame[0, ..., :3].detach().cpu().numpy().clip(0.0, 1.0) * 255.0).round().astype(np.uint8)
            Image.fromarray(arr).save(img_path)
            meta["saved"] = True
            meta["last_frame_file"] = os.path.basename(img_path)
            if audio is not None and self._save_wav_tail(wav_path, audio, tail_audio_sec):
                meta["audio_tail_saved"] = True
                meta["audio_tail_file"] = os.path.basename(wav_path)
            with open(meta_path, "w", encoding="utf-8") as fh:
                json.dump(meta, fh, indent=2, ensure_ascii=False)
            LOGGER.info("[LTX25StudioShotHandoff] Saved %s", meta_path)

        return (images, last_frame, json.dumps(meta, ensure_ascii=False))


class LTX25StudioVRAMCleanup:
    """Pass-through VRAM cleanup between heavy sampling, upscaling, and high-res VAE decoding."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "unload_all_models": ("BOOLEAN", {"default": False}),
            },
            "optional": {
                "data": (ANY,),
            },
        }

    RETURN_TYPES = (ANY,)
    RETURN_NAMES = ("data",)
    FUNCTION = "cleanup"
    CATEGORY = CATEGORY

    def cleanup(self, unload_all_models: bool = False, data=None):
        if unload_all_models:
            try:
                import comfy.model_management as mm  # type: ignore

                mm.unload_all_models()
            except Exception:
                pass
        gc.collect()
        if torch.cuda.is_available():
            try:
                torch.cuda.empty_cache()
            except Exception:
                pass
        try:
            import comfy.model_management as mm  # type: ignore

            mm.soft_empty_cache()
        except Exception:
            pass
        return (data,)


class LTX25StudioDialogueDirector:
    """Beginner-friendly switch board + pro free-script director preserving raw multilingual dialogue.

    Separates auto-translated scene descriptions from raw native-language spoken quotes
    (Korean, Japanese, English, Chinese) and supports Solo, 2-Speaker back-and-forth, and
    Pro multi-speaker custom scripts.
    """

    MODE_OFF = "0: Off (No Dialogue / Scene Only)"
    MODE_SOLO = "1: Solo (1 Speaker)"
    MODE_DUAL = "2: Dual (2-Speaker Back & Forth)"
    MODE_MULTI = "3: Multi / Free Script (Pro)"

    LANGUAGES = [
        "Auto",
        "English",
        "Korean (한국어)",
        "Japanese (日本語)",
        "Chinese (中文)",
        "Spanish (Español)",
        "French (Français)",
        "German (Deutsch)",
        "Portuguese (Português)",
    ]
    SPEAKER_A_CUES = [
        "Auto (Main Subject)",
        "Woman on the Left",
        "Woman on the Right",
        "Man on the Left",
        "Man on the Right",
        "Center Subject",
    ]
    SPEAKER_B_CUES = [
        "Auto (Second Subject)",
        "Man on the Right",
        "Woman on the Right",
        "Man on the Left",
        "Woman on the Left",
    ]
    VOICES_A = [
        "Auto",
        "Warm 20s Female",
        "Bright Cute Female",
        "Husky Alto Female",
        "Calm Deep Male",
        "Soft Young Male",
        "Documentary Narrator",
        "Custom",
    ]
    VOICES_B = [
        "Auto",
        "Calm Deep Male",
        "Soft Young Male",
        "Warm 20s Female",
        "Bright Cute Female",
        "Husky Alto Female",
        "Custom",
    ]
    TONES = [
        "Natural Warm",
        "Gentle Whisper (ASMR)",
        "Cheerful Playful",
        "Emotional Soft",
        "Calm Narration",
        "Soft Singing / Humming",
        "Custom",
    ]
    MIC_SPACES = [
        "Close-Mic Studio",
        "Natural Room",
        "Cozy Cafe Ambience",
        "Outdoor Breeze",
        "Cinema Hall Reverb",
        "Custom",
    ]
    AMBIENCES = [
        "None (Clean Voice)",
        "Quiet Room Tone",
        "Soft Acoustic Guitar",
        "Cafe Chatter & Cups",
        "Gentle Rain & Window",
        "Soft Cinematic Pad",
        "Custom",
    ]

    _LANG_MAP = {
        "Korean (한국어)": "Korean",
        "Japanese (日本語)": "Japanese",
        "English": "English",
        "Chinese (中文)": "Mandarin Chinese",
        "Spanish (Español)": "Spanish",
        "French (Français)": "French",
        "German (Deutsch)": "German",
        "Portuguese (Português)": "Portuguese",
    }
    _SUBJ_MAP = {
        "Auto (Main Subject)": "the subject",
        "Woman on the Left": "the woman on the left",
        "Woman on the Right": "the woman on the right",
        "Man on the Left": "the man on the left",
        "Man on the Right": "the man on the right",
        "Center Subject": "the person in the center",
        "Auto (Second Subject)": "the second person",
    }
    _VOICE_MAP = {
        "Warm 20s Female": "a warm gentle 20s female voice",
        "Bright Cute Female": "a bright cheerful young female voice",
        "Husky Alto Female": "a soft husky alto female voice",
        "Calm Deep Male": "a calm deep male baritone voice",
        "Soft Young Male": "a soft friendly young male voice",
        "Documentary Narrator": "a clear composed narrator voice",
    }
    _TONE_MAP = {
        "Natural Warm": "in a natural warm conversational tone",
        "Gentle Whisper (ASMR)": "in a soft intimate ASMR whisper",
        "Cheerful Playful": "in a bright playful upbeat tone",
        "Emotional Soft": "in a tender emotional voice",
        "Calm Narration": "in a steady calm narration style",
        "Soft Singing / Humming": "softly singing with gentle melody",
    }
    _MIC_MAP = {
        "Close-Mic Studio": "captured with close-mic studio clarity",
        "Natural Room": "recorded with natural indoor acoustics",
        "Cozy Cafe Ambience": "recorded in a cozy cafe space",
        "Outdoor Breeze": "captured outdoors with gentle open-air acoustics",
        "Cinema Hall Reverb": "with subtle wide cinema hall reverb",
    }
    _AMB_MAP = {
        "Quiet Room Tone": "quiet studio room ambience",
        "Soft Acoustic Guitar": "very soft warm acoustic guitar in the background",
        "Cafe Chatter & Cups": "soft distant cafe ambience and faint ceramic cups",
        "Gentle Rain & Window": "gentle soft rain outside the window",
        "Soft Cinematic Pad": "subtle warm ambient cinematic pad underneath",
    }

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "scene_prompt": ("STRING", {"default": "", "multiline": True, "forceInput": True}),
                "speaker_mode": (
                    [cls.MODE_OFF, cls.MODE_SOLO, cls.MODE_DUAL, cls.MODE_MULTI],
                    {"default": cls.MODE_OFF},
                ),
                "language": (cls.LANGUAGES, {"default": "Auto"}),
                "speaker_a_cue": (cls.SPEAKER_A_CUES, {"default": "Auto (Main Subject)"}),
                "voice_a": (cls.VOICES_A, {"default": "Warm 20s Female"}),
                "acting_tone": (cls.TONES, {"default": "Natural Warm"}),
                "dialogue_a": ("STRING", {"default": "", "multiline": True}),
                "speaker_b_cue": (cls.SPEAKER_B_CUES, {"default": "Man on the Right"}),
                "voice_b": (cls.VOICES_B, {"default": "Calm Deep Male"}),
                "dialogue_b": ("STRING", {"default": "", "multiline": True}),
                "mic_space": (cls.MIC_SPACES, {"default": "Close-Mic Studio"}),
                "ambience_cue": (cls.AMBIENCES, {"default": "None (Clean Voice)"}),
                "custom_audio_prompt": ("STRING", {"default": "", "multiline": True}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("final_prompt", "director_summary")
    FUNCTION = "direct"
    CATEGORY = CATEGORY

    def direct(
        self,
        scene_prompt: str,
        speaker_mode: str = MODE_OFF,
        language: str = "Auto",
        speaker_a_cue: str = "Auto (Main Subject)",
        voice_a: str = "Warm 20s Female",
        acting_tone: str = "Natural Warm",
        dialogue_a: str = "",
        speaker_b_cue: str = "Man on the Right",
        voice_b: str = "Calm Deep Male",
        dialogue_b: str = "",
        mic_space: str = "Close-Mic Studio",
        ambience_cue: str = "None (Clean Voice)",
        custom_audio_prompt: str = "",
    ):
        scene = str(scene_prompt or "").strip()
        if scene and scene[-1] not in ".!?。！？":
            scene += "."
        dlg_a = str(dialogue_a or "").strip().strip('"').strip()
        dlg_b = str(dialogue_b or "").strip().strip('"').strip()
        custom = str(custom_audio_prompt or "").strip()
        mode = str(speaker_mode or self.MODE_OFF)

        lang_en = self._LANG_MAP.get(language, "")
        subj_a = self._SUBJ_MAP.get(speaker_a_cue, "the subject")
        subj_b = self._SUBJ_MAP.get(speaker_b_cue, "the second person")
        va_en = self._VOICE_MAP.get(voice_a, "")
        vb_en = self._VOICE_MAP.get(voice_b, "")
        tone_en = self._TONE_MAP.get(acting_tone, "")
        mic_en = self._MIC_MAP.get(mic_space, "")
        amb_en = self._AMB_MAP.get(ambience_cue, "")

        def _tidy(parts: list[str]) -> str:
            txt = " ".join(p.strip() for p in parts if p and p.strip())
            txt = re.sub(r",\s*,", ",", txt)
            txt = re.sub(r"\s{2,}", " ", txt)
            txt = re.sub(r"\s+\.", ".", txt)
            return txt.strip()

        # Mode 3: Pro Free Script
        if mode.startswith("3:"):
            final = _tidy([scene, custom])
            summary = "Multi / Pro Free Script"
            LOGGER.info("[LTX25StudioDialogueDirector] %s -> %s", summary, final)
            return (final, summary)

        # Mode 0: Off (No Dialogue / Scene Only)
        if mode.startswith("0:"):
            extras = [p for p in (amb_en, custom) if p]
            if not extras:
                return (scene, "Dialogue OFF (Scene Only)")
            extra_txt = ", ".join(extras)
            extra_cap = extra_txt[0].upper() + extra_txt[1:] + ("." if extra_txt[-1] not in ".!?" else "")
            final = _tidy([scene, extra_cap])
            return (final, f"Dialogue OFF | {extra_txt[:48]}")

        # Shared acoustic tail (properly capitalized sentence)
        audio_tail_parts = []
        if mic_en:
            audio_tail_parts.append(mic_en)
        if amb_en:
            audio_tail_parts.append(amb_en)
        audio_tail = ""
        if audio_tail_parts:
            raw_tail = ", ".join(audio_tail_parts)
            audio_tail = raw_tail[0].upper() + raw_tail[1:] + "."

        # Mode 1: Solo (1 Speaker)
        if mode.startswith("1:"):
            desc = []
            if lang_en:
                desc.append(f"in {lang_en}")
            if va_en:
                desc.append(f"with {va_en}")
            if tone_en:
                desc.append(tone_en)
            desc_txt = " ".join(desc)
            if dlg_a:
                line = f'{subj_a.capitalize()} speaks clearly {desc_txt}, natural expressive lip movement, saying: "{dlg_a}".'
            elif desc_txt:
                line = f"{subj_a.capitalize()} vocalizes softly {desc_txt}."
            else:
                line = ""
            final = _tidy([scene, line, audio_tail, custom])
            summary = f"Solo | {lang_en or 'Auto'} | {voice_a} | {acting_tone}"
            LOGGER.info("[LTX25StudioDialogueDirector] %s -> %s", summary, final)
            return (final, summary)

        # Mode 2: Dual (2-Speaker Back & Forth)
        turn_blocks = []
        lang_tag = f"in {lang_en} " if lang_en else ""
        va_tag = f"with {va_en}, " if va_en else ""
        vb_tag = f"with {vb_en}, " if vb_en else ""
        tone_tag = f"{tone_en}, " if tone_en else ""
        if dlg_a:
            turn_blocks.append(f'First, {subj_a} speaks clearly {lang_tag}{va_tag}{tone_tag}natural lip movement, saying: "{dlg_a}".')
        if dlg_b:
            turn_blocks.append(f'Then, {subj_b} responds naturally {lang_tag}{vb_tag}natural lip movement, saying: "{dlg_b}".')
        final = _tidy([scene, " ".join(turn_blocks), audio_tail, custom])
        summary = f"Dual | {lang_en or 'Auto'} | A:{voice_a} / B:{voice_b}"
        LOGGER.info("[LTX25StudioDialogueDirector] %s -> %s", summary, final)
        return (final, summary)


def _list_ingredient_loras() -> tuple[list[str], str]:
    choices = ["None (Disabled)"]
    default_pick = "None (Disabled)"
    try:
        import folder_paths  # type: ignore

        found = sorted(folder_paths.get_filename_list("loras"))
        choices.extend(found)
        for fname in found:
            if "ic-lora-ingredients" in fname.lower():
                default_pick = fname
                break
    except Exception:
        pass
    return choices, default_pick


class LTX25StudioV2VControl:
    """Lazy V2V control router for Mode 8: Raw Motion / Pose / Depth / Canny."""

    CTRL_RAW = "1: Raw Motion (Direct)"
    CTRL_POSE = "2: Pose (DWPreprocessor)"
    CTRL_DEPTH = "3: Depth (DepthAnythingV2)"
    CTRL_CANNY = "4: Canny Edges"

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (LTX_MODES, {"default": LTX_MODES[1]}),
                "control_type": (
                    [cls.CTRL_RAW, cls.CTRL_POSE, cls.CTRL_DEPTH, cls.CTRL_CANNY],
                    {"default": cls.CTRL_RAW},
                ),
                "v2v_strength": ("FLOAT", {"default": 0.85, "min": 0.0, "max": 2.0, "step": 0.05}),
            },
            "optional": {
                "raw_video": ("IMAGE", {"lazy": True}),
                "pose_video": ("IMAGE", {"lazy": True}),
                "depth_video": ("IMAGE", {"lazy": True}),
                "canny_video": ("IMAGE", {"lazy": True}),
                "mode_override": ("STRING", {"default": "", "forceInput": True}),
            },
        }

    RETURN_TYPES = ("IMAGE", "FLOAT", "STRING")
    RETURN_NAMES = ("control_frames", "v2v_strength", "v2v_info")
    FUNCTION = "route"
    CATEGORY = CATEGORY

    @staticmethod
    def _pick_key(control_type: str) -> str:
        s = str(control_type or "")
        if s.startswith("2:") or "pose" in s.lower():
            return "pose_video"
        if s.startswith("3:") or "depth" in s.lower():
            return "depth_video"
        if s.startswith("4:") or "canny" in s.lower():
            return "canny_video"
        return "raw_video"

    def check_lazy_status(self, mode, control_type, mode_override=None, **kwargs):
        if not _eff_mode(mode, mode_override).startswith("8:"):
            return []
        key = self._pick_key(control_type)
        if key in kwargs and kwargs.get(key) is None:
            return [key]
        return []

    def route(
        self,
        mode: str,
        control_type: str = CTRL_RAW,
        v2v_strength: float = 0.85,
        raw_video=None,
        pose_video=None,
        depth_video=None,
        canny_video=None,
        mode_override=None,
    ):
        if not _eff_mode(mode, mode_override).startswith("8:"):
            dummy = torch.zeros((1, 64, 64, 3), dtype=torch.float32)
            return (dummy, 0.0, "V2V Control OFF (Modes 1-7)")

        chosen_map = {
            "raw_video": raw_video,
            "pose_video": pose_video,
            "depth_video": depth_video,
            "canny_video": canny_video,
        }
        key = self._pick_key(control_type)
        frames = chosen_map.get(key)
        if frames is None:
            frames = raw_video
        if frames is None:
            dummy = torch.zeros((1, 64, 64, 3), dtype=torch.float32)
            return (dummy, 0.0, f"V2V waiting for {key}")
        n = int(frames.shape[0])
        h = int(frames.shape[1])
        w = int(frames.shape[2])
        info = f"V2V Active | {control_type} | {n}f @ {w}x{h} | strength={v2v_strength:.2f}"
        LOGGER.info("[LTX25StudioV2VControl] %s", info)
        return (frames, float(v2v_strength), info)


class LTX25StudioContinueLoader:
    """Loads previous ShotHandoff last.png + tail.wav (48kHz) for 1-click AV-Extend multi-shot chaining."""

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "enable_continue": ("BOOLEAN", {"default": False}),
                "shot_name": ("STRING", {"default": "ltx25_shot_01", "multiline": False}),
            },
            "optional": {
                "fallback_image": ("IMAGE",),
                "fallback_audio": ("AUDIO",),
            },
        }

    RETURN_TYPES = ("IMAGE", "AUDIO", "STRING")
    RETURN_NAMES = ("start_image", "ref_voice_audio", "continue_status")
    FUNCTION = "load_handoff"
    CATEGORY = CATEGORY

    @staticmethod
    def _read_wav_stereo(path: str, target_sr: int = 48000):
        import numpy as np

        with wave.open(path, "rb") as wf:
            ch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            raw = wf.readframes(wf.getnframes())
        if sw == 2:
            arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        elif sw == 4:
            arr = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
        else:
            arr = (np.frombuffer(raw, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
        if ch > 1:
            arr = arr.reshape(-1, ch).T
        else:
            arr = np.vstack([arr, arr])
        t = torch.from_numpy(arr[:2].copy()).unsqueeze(0)
        if sr != target_sr:
            t = _resample_waveform(t, sr, target_sr)
        return {"waveform": t, "sample_rate": target_sr}

    def load_handoff(self, enable_continue: bool = False, shot_name: str = "ltx25_shot_01", fallback_image=None, fallback_audio=None):
        if not enable_continue:
            return (fallback_image, fallback_audio, "Continue OFF (Normal Single Shot)")

        import folder_paths  # type: ignore
        import numpy as np
        from PIL import Image

        safe_name = _sanitize_shot_name(shot_name)
        h_dir = os.path.join(folder_paths.get_output_directory(), "shot_handoff", safe_name)
        img_path = os.path.join(h_dir, "last.png")
        wav_path = os.path.join(h_dir, "tail.wav")

        loaded_img = fallback_image
        loaded_aud = fallback_audio
        parts: list[str] = []

        if os.path.isfile(img_path):
            im = Image.open(img_path).convert("RGB")
            loaded_img = torch.from_numpy(np.asarray(im, dtype=np.float32) / 255.0).unsqueeze(0)
            parts.append(f"last.png ({im.width}x{im.height})")
        else:
            parts.append("last.png MISSING")

        if os.path.isfile(wav_path):
            loaded_aud = self._read_wav_stereo(wav_path, target_sr=48000)
            dur = float(loaded_aud["waveform"].shape[-1]) / 48000.0
            parts.append(f"tail.wav ({dur:.2f}s)")
        else:
            parts.append("tail.wav MISSING")

        status = f"AV-Extend [{safe_name}]: " + " + ".join(parts)
        LOGGER.info("[LTX25StudioContinueLoader] %s", status)
        return (loaded_img, loaded_aud, status)


class LTX25StudioIngredientSheet:
    """Auto-composes official Lightricks 768x448 thin-grid Ingredients sheets + Stage 1/2 routing.

    Pass-through with zero disk I/O / zero LoRA overhead in Modes 1-6 & 8.
    In Mode 7 (Ingredients):
      - Auto-builds a tightly packed 768x448 6px black-grid sheet (Char Close-up + Full-Body + Setting).
      - Applies Ingredients IC-LoRA to Stage 1 model ONLY (Stage 2 keeps clean base sol-attn model).
      - Formats exact Lightricks '### Reference Sheet Description ... ### Target Description ...' trigger
        for Stage 1 while forwarding clean Target Description ONLY to Stage 2.
      - Routes 'euler_ancestral' to Stage 1 (official Ingredients workflow sampler).
    """

    LAYOUTS = [
        "Auto Grid (Char + FullBody + Setting)",
        "Auto Grid (Char + Setting)",
        "Use [M-1] Custom Sheet Directly",
    ]
    DEFAULT_SHEET_DESC = (
        "Top Row Left (Character): Close-up portrait of the main character. "
        "Top Row Right (Character): Full-body turnaround of the same character wearing their complete outfit. "
        "Bottom Row (Setting): Wide shot of the target background environment."
    )

    def __init__(self):
        self._lora_cache: tuple[str, object, dict] | None = None

    @classmethod
    def INPUT_TYPES(cls):
        lora_choices, default_ing_lora = _list_ingredient_loras()
        return {
            "required": {
                "base_model": ("MODEL",),
                "target_prompt": ("STRING", {"default": "", "multiline": True, "forceInput": True}),
                "base_sampler": (ANY,),
                "mode": (LTX_MODES, {"default": LTX_MODES[1]}),
                "sheet_layout": (cls.LAYOUTS, {"default": cls.LAYOUTS[0]}),
                "ingredients_lora": (lora_choices, {"default": default_ing_lora}),
                "lora_strength": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.5, "step": 0.05}),
                "sheet_description": ("STRING", {"default": cls.DEFAULT_SHEET_DESC, "multiline": True}),
            },
            "optional": {
                "char_closeup": ("IMAGE",),
                "char_fullbody": ("IMAGE",),
                "setting_image": ("IMAGE",),
                "mode_override": ("STRING", {"default": "", "forceInput": True}),
            },
        }

    RETURN_TYPES = ("MODEL", "STRING", "STRING", "IMAGE", ANY, "INT", "STRING")
    RETURN_NAMES = (
        "s1_model",
        "s1_prompt",
        "s2_prompt",
        "ingredient_sheet",
        "s1_sampler",
        "downscale_factor",
        "sheet_info",
    )
    FUNCTION = "build"
    CATEGORY = CATEGORY

    @staticmethod
    def _tensor_to_pil(img_tensor):
        import numpy as np
        from PIL import Image

        arr = img_tensor[0].detach().cpu().clamp(0.0, 1.0).numpy()
        return Image.fromarray((arr * 255.0).round().astype(np.uint8), mode="RGB")

    @staticmethod
    def _pil_to_tensor(pil_img):
        import numpy as np

        arr = np.asarray(pil_img.convert("RGB"), dtype=np.float32) / 255.0
        return torch.from_numpy(arr).unsqueeze(0)

    @staticmethod
    def _sample_edge_bg(pil_img) -> tuple[int, int, int]:
        import numpy as np

        arr = np.asarray(pil_img.convert("RGB"), dtype=np.uint8)
        h, w, _ = arr.shape
        p = max(2, min(12, h // 20, w // 20))
        corners = np.concatenate(
            [
                arr[:p, :p].reshape(-1, 3),
                arr[:p, w - p :].reshape(-1, 3),
                arr[h - p :, :p].reshape(-1, 3),
                arr[h - p :, w - p :].reshape(-1, 3),
            ],
            axis=0,
        )
        med = np.median(corners, axis=0)
        return (int(med[0]), int(med[1]), int(med[2]))

    def _compose_sheet(self, sheet_layout: str, char_closeup, char_fullbody, setting_image):
        from PIL import Image, ImageOps

        W, H, G = 768, 448, 6

        def fit_cover(im, tw: int, th: int, centering=(0.5, 0.5)):
            return ImageOps.fit(im, (tw, th), method=Image.Resampling.LANCZOS, centering=centering)

        def fit_contain_auto_bg(im, tw: int, th: int, pad: int = 4):
            bg = self._sample_edge_bg(im)
            panel = Image.new("RGB", (tw, th), bg)
            c = im.copy()
            c.thumbnail((max(1, tw - pad * 2), max(1, th - pad * 2)), Image.Resampling.LANCZOS)
            panel.paste(c, ((tw - c.width) // 2, (th - c.height) // 2))
            return panel

        c_pil = self._tensor_to_pil(char_closeup) if char_closeup is not None else None
        f_pil = self._tensor_to_pil(char_fullbody) if char_fullbody is not None else None
        s_pil = self._tensor_to_pil(setting_image) if setting_image is not None else None

        if sheet_layout == self.LAYOUTS[2] and c_pil is not None:
            return fit_cover(c_pil, W, H, centering=(0.5, 0.5)), "Custom Sheet (768x448)"

        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        primary = c_pil or f_pil or s_pil
        if primary is None:
            return canvas, "Empty sheet (no input image)"

        # If Setting image is missing, pack cleanly into full-height 2-column grid (zero empty black voids)
        if s_pil is None:
            if c_pil is not None and f_pil is not None:
                cw = (W - G * 3) // 2
                ch = H - G * 2
                canvas.paste(fit_cover(c_pil, cw, ch, centering=(0.5, 0.30)), (G, G))
                canvas.paste(fit_contain_auto_bg(f_pil, cw, ch, pad=4), (G * 2 + cw, G))
                return canvas, "Auto Grid 2-Col (Char + FullBody, no Setting)"
            canvas.paste(fit_cover(primary, W - G * 2, H - G * 2, centering=(0.5, 0.35)), (G, G))
            return canvas, "Single Panel (768x448)"

        # Official full-frame grid: Top Row h=250 (y: 6..256), Bottom Row Setting h=180 (y: 262..442)
        top_h = 250
        bot_y = G + top_h + G
        bot_h = H - bot_y - G
        full_w = W - G * 2

        if sheet_layout == self.LAYOUTS[1] or (c_pil is None) != (f_pil is None):
            top_im = c_pil if c_pil is not None else f_pil
            if c_pil is not None:
                canvas.paste(fit_cover(top_im, full_w, top_h, centering=(0.5, 0.30)), (G, G))
            else:
                canvas.paste(fit_contain_auto_bg(top_im, full_w, top_h, pad=4), (G, G))
            tag = "Auto Grid (Char + Setting)"
        else:
            half_w = (W - G * 3) // 2
            canvas.paste(fit_cover(c_pil, half_w, top_h, centering=(0.5, 0.30)), (G, G))
            canvas.paste(fit_contain_auto_bg(f_pil, half_w, top_h, pad=4), (G * 2 + half_w, G))
            tag = "Auto Grid (Char + FullBody + Setting)"

        canvas.paste(fit_cover(s_pil, full_w, bot_h, centering=(0.5, 0.5)), (G, bot_y))
        return canvas, tag

    def _apply_lora(self, base_model, lora_name: str, strength: float):
        if not lora_name or lora_name == "None (Disabled)" or float(strength) <= 0.0:
            return base_model, 1, "No LoRA"
        import comfy.sd  # type: ignore
        import comfy.utils  # type: ignore
        import folder_paths  # type: ignore

        lora_path = folder_paths.get_full_path("loras", lora_name)
        if not lora_path or not os.path.isfile(lora_path):
            LOGGER.warning("[LTX25StudioIngredientSheet] LoRA not found: %s", lora_name)
            return base_model, 1, f"LoRA missing: {lora_name}"

        if self._lora_cache is not None and self._lora_cache[0] == lora_path:
            _, lora, metadata = self._lora_cache
        else:
            lora, metadata = comfy.utils.load_torch_file(lora_path, safe_load=True, return_metadata=True)
            metadata = metadata or {}
            self._lora_cache = (lora_path, lora, metadata)

        ds = 1
        try:
            ds = max(1, round(float(next(v for k, v in metadata.items() if k.endswith("reference_downscale_factor")))))
        except (StopIteration, TypeError, ValueError):
            ds = 1

        model_lora, _ = comfy.sd.load_lora_for_models(base_model, None, lora, float(strength), 0)
        return model_lora, ds, f"LoRA={os.path.basename(lora_path)} ({strength:.2f}, ds={ds})"

    def build(
        self,
        base_model,
        target_prompt: str,
        base_sampler,
        mode: str = LTX_MODES[1],
        sheet_layout: str = LAYOUTS[0],
        ingredients_lora: str = "None (Disabled)",
        lora_strength: float = 1.0,
        sheet_description: str = DEFAULT_SHEET_DESC,
        char_closeup=None,
        char_fullbody=None,
        setting_image=None,
        mode_override=None,
    ):
        clean_target = str(target_prompt or "").strip()
        if not _eff_mode(mode, mode_override).startswith("7:"):
            dummy = torch.zeros((1, 64, 64, 3), dtype=torch.float32)
            return (base_model, clean_target, clean_target, dummy, base_sampler, 1, "Ingredients OFF (Pass-through)")

        sheet_pil, layout_tag = self._compose_sheet(sheet_layout, char_closeup, char_fullbody, setting_image)
        sheet_tensor = self._pil_to_tensor(sheet_pil)
        s1_model, ds_factor, lora_tag = self._apply_lora(base_model, ingredients_lora, lora_strength)

        desc = str(sheet_description or self.DEFAULT_SHEET_DESC).strip()
        if desc.startswith("### Reference Sheet Description"):
            s1_prompt = f"{desc} ### Target Description {clean_target}".strip()
        else:
            s1_prompt = f"### Reference Sheet Description {desc} ### Target Description {clean_target}".strip()

        info = f"{layout_tag} | {lora_tag} | S1=euler_ancestral"
        LOGGER.info("[LTX25StudioIngredientSheet] %s", info)
        return (s1_model, s1_prompt, clean_target, sheet_tensor, "euler_ancestral", ds_factor, info)



class LTX25StudioShotDirector:
    """Camera / framing / lighting director.

    Compiles beginner-friendly dropdowns into LTX-style cinematography language and prepends it to the
    scene prompt. With every choice left on "Auto" and the guard OFF the scene prompt passes through
    untouched, so existing workflows behave exactly as before.
    """

    AUTO = "Auto (No Hint)"
    SHOT_SIZES = {
        AUTO: "",
        "Extreme Close-Up": "extreme close-up shot",
        "Close-Up": "close-up shot of the face",
        "Medium Close-Up (Bust)": "medium close-up shot from the chest up",
        "Medium Shot (Waist-Up)": "medium shot from the waist up",
        "Cowboy Shot (Knees-Up)": "cowboy shot framed from the knees up",
        "Full Body Shot": "full-body shot with the entire figure visible from head to feet",
        "Wide Establishing Shot": "wide establishing shot showing the surrounding environment",
    }
    CAMERA_MOVES = {
        AUTO: "",
        "Static (Locked-Off Tripod)": "The camera is a locked-off static tripod shot with no camera movement, no zoom, no pan and no tilt.",
        "Slow Push-In (Dolly In)": "The camera performs a slow, smooth dolly push-in toward the subject.",
        "Slow Pull-Out (Dolly Out)": "The camera performs a slow, smooth dolly pull-out away from the subject.",
        "Pan Left": "The camera pans smoothly to the left.",
        "Pan Right": "The camera pans smoothly to the right.",
        "Tilt Up": "The camera tilts slowly upward.",
        "Tilt Down": "The camera tilts slowly downward.",
        "Orbit Around Subject": "The camera orbits slowly around the subject while keeping them centered.",
        "Handheld Natural": "The camera has a subtle natural handheld sway.",
        "Crane Up (Jib Up)": "The camera rises smoothly on a crane, revealing more of the scene.",
        "Tracking Follow": "The camera tracks and follows the subject smoothly.",
    }
    ANGLES = {
        AUTO: "",
        "Eye Level": "shot at eye level",
        "Low Angle": "shot from a low angle looking up",
        "High Angle": "shot from a high angle looking down",
        "Over-the-Shoulder": "over-the-shoulder composition",
        "Dutch (Tilted)": "slightly tilted dutch angle",
    }
    LENSES = {
        AUTO: "",
        "24mm Wide": "wide-angle 24mm lens look",
        "35mm Natural": "natural 35mm lens look",
        "50mm Portrait": "50mm portrait lens look with gentle depth of field",
        "85mm Telephoto Portrait": "85mm telephoto portrait lens look with shallow depth of field and soft background blur",
    }
    LIGHT_TIMES = {
        AUTO: "",
        "Golden Hour Warm": "warm golden hour sunlight",
        "Soft Overcast Daylight": "soft diffused overcast daylight",
        "Bright Studio Softbox": "clean bright studio softbox lighting",
        "Blue Hour Dusk": "cool blue hour twilight light",
        "Night Neon": "night scene lit by colorful neon signs",
        "Candle / Warm Interior": "warm low interior lamp or candle light",
        "Dramatic Rim Light": "dramatic rim lighting separating the subject from the background",
    }
    LIGHT_DIRS = {
        AUTO: "",
        "Front": "light coming from the front",
        "Side (Left)": "key light coming from the left side",
        "Side (Right)": "key light coming from the right side",
        "Backlit / Rim": "strong backlight creating a glowing rim around the subject",
        "Top": "light coming from above",
    }
    MOODS = {
        AUTO: "",
        "Soft & Gentle": "soft, gentle and low-contrast mood",
        "High Contrast Cinematic": "high-contrast cinematic look",
        "Moody Low-Key": "moody low-key look with deep shadows",
        "Bright & Airy": "bright, airy and clean look",
    }
    FRAMING_GUARD_TEXT = (
        "All subjects stay fully inside the frame with comfortable headroom above their heads, "
        "and the shot size and framing stay consistent throughout the entire clip with no gradual zoom-in."
    )

    @staticmethod
    def _wrap180(deg: float) -> float:
        d = (float(deg) + 180.0) % 360.0 - 180.0
        return d

    @staticmethod
    def _dist_to_shot(dist: float) -> str:
        if dist < 1.0:
            return "extreme close-up shot"
        if dist < 1.55:
            return "close-up shot of the face"
        if dist < 2.15:
            return "medium close-up shot from the chest up"
        if dist < 2.8:
            return "medium shot from the waist up"
        if dist < 3.4:
            return "cowboy shot framed from the knees up"
        if dist < 4.05:
            return "full-body shot showing the entire figure from head to feet"
        return "wide establishing shot showing the surrounding environment"

    @staticmethod
    def _elev_to_angle(elev: float) -> str:
        if elev <= -22.0:
            return "dramatic low angle looking steeply upward"
        if elev <= -8.0:
            return "low angle looking slightly upward"
        if elev < 12.0:
            return "eye level"
        if elev < 35.0:
            return "high angle looking down"
        return "overhead high angle looking steeply down"

    @staticmethod
    def _az_to_view(az: float) -> str:
        a = ((float(az) + 180.0) % 360.0) - 180.0
        aa = abs(a)
        side = "left" if a < 0 else "right"
        if aa <= 20.0:
            return "straight-on front view"
        if aa <= 65.0:
            return f"front-{side} three-quarter view"
        if aa <= 115.0:
            return f"{side} side profile view"
        if aa <= 155.0:
            return f"rear-{side} over-the-shoulder view"
        return "rear view from behind"

    @staticmethod
    def _fov_to_lens(fov_mm: int) -> str:
        if fov_mm <= 28:
            return "wide-angle 24mm lens look"
        if fov_mm <= 42:
            return "natural 35mm lens look"
        if fov_mm <= 65:
            return "50mm portrait lens look with gentle depth of field"
        return "85mm telephoto portrait lens look with shallow depth of field and soft background blur"

    _TEMP_MAP = {
        "gold": "warm golden hour sunlight",
        "studio": "clean neutral studio softbox lighting",
        "daylight": "soft diffused natural daylight",
        "blue": "cool blue hour twilight lighting",
        "neon": "colorful cyberpunk neon accent lighting",
        "candle": "warm low interior candlelight",
    }

    @classmethod
    def _compile_3d_stage(cls, stage: dict) -> tuple[list[str], dict]:
        cam_a = stage.get("camA") or {}
        cam_b = stage.get("camB") or cam_a
        a_az = cls._wrap180(float(cam_a.get("az", 0.0)))
        a_dist = min(4.5, max(0.6, float(cam_a.get("dist", 2.4))))
        a_elev = min(65.0, max(-45.0, float(cam_a.get("elev", 5.0))))
        b_az = cls._wrap180(float(cam_b.get("az", a_az)))
        b_dist = min(4.5, max(0.6, float(cam_b.get("dist", a_dist))))
        b_elev = min(65.0, max(-45.0, float(cam_b.get("elev", a_elev))))
        fov_mm = int(stage.get("fov_mm", 50) or 50)

        start_shot = cls._dist_to_shot(a_dist)
        end_shot = cls._dist_to_shot(b_dist)
        start_view = cls._az_to_view(a_az)
        start_angle = cls._elev_to_angle(a_elev)
        lens_desc = cls._fov_to_lens(fov_mm)

        parts: list[str] = [
            f"{start_shot[0].upper() + start_shot[1:]}, {start_view}, shot at {start_angle}, {lens_desc}."
        ]

        d_az = cls._wrap180(b_az - a_az)
        d_dist = b_dist - a_dist
        d_elev = b_elev - a_elev

        if abs(d_az) < 6.0 and abs(d_dist) < 0.2 and abs(d_elev) < 6.0:
            parts.append(
                "The camera is a locked-off static tripod shot with no camera movement, no zoom, no pan and no tilt."
            )
            move_type = "static"
        else:
            moves: list[str] = []
            if abs(d_az) >= 6.0:
                direction = "clockwise" if d_az > 0 else "counter-clockwise"
                end_view = cls._az_to_view(b_az)
                moves.append(f"orbits smoothly {direction} around the subject toward a {end_view}")
            if abs(d_dist) >= 0.2:
                if d_dist < 0:
                    moves.append(f"performs a smooth dolly push-in to a {end_shot}")
                else:
                    moves.append(f"pulls back smoothly to a {end_shot}")
            if abs(d_elev) >= 6.0:
                if d_elev > 0:
                    moves.append("rises gently on a crane to a higher angle")
                else:
                    moves.append("descends smoothly to a lower angle")
            parts.append("The camera " + " and ".join(moves) + ".")
            move_type = "trajectory"

        light = stage.get("light") or {}
        light_meta: dict = {"enabled": False}
        if bool(light.get("enabled", False)):
            l_az = cls._wrap180(float(light.get("az", -40.0)))
            l_elev = min(80.0, max(-60.0, float(light.get("elev", 30.0))))
            l_temp = str(light.get("temp", "gold") or "gold").lower()
            l_int = min(1.5, max(0.1, float(light.get("intensity", 0.75))))
            l_rim = bool(light.get("rim", False))

            cam_mid_az = cls._wrap180(a_az + d_az * 0.5)
            rel_az = cls._wrap180(l_az - cam_mid_az)
            abs_rel = abs(rel_az)
            side = "left" if rel_az < 0 else "right"
            if abs_rel <= 25.0:
                dir_desc = "front-facing key light"
            elif abs_rel <= 70.0:
                dir_desc = f"key light from the front-{side}"
            elif abs_rel <= 115.0:
                dir_desc = f"strong side key light from the {side}"
            else:
                dir_desc = f"dramatic backlit key light from behind-{side}"

            if l_elev < -15.0:
                el_desc = "angled upward from below"
            elif l_elev < 15.0:
                el_desc = "at eye level"
            elif l_elev < 55.0:
                el_desc = "from a classic elevated 45-degree angle"
            else:
                el_desc = "overhead from directly above"

            if l_int < 0.45:
                int_desc = "soft low-contrast"
            elif l_int < 0.9:
                int_desc = "balanced cinematic"
            else:
                int_desc = "dramatic high-contrast"

            temp_desc = cls._TEMP_MAP.get(l_temp, cls._TEMP_MAP["gold"])
            l_sentence = f"Lighting: {int_desc} {temp_desc}, {dir_desc} {el_desc}"
            if l_rim:
                l_sentence += ", with a crisp rim backlight separating the subject from the background"
            parts.append(l_sentence + ".")
            light_meta = {
                "enabled": True,
                "az": round(l_az, 1),
                "rel_az": round(rel_az, 1),
                "elev": round(l_elev, 1),
                "temp": l_temp,
                "intensity": round(l_int, 2),
                "rim": l_rim,
            }

        path_meta = {
            "source": "LTX25StudioShotDirector3D",
            "move_type": move_type,
            "fov_mm": fov_mm,
            "camA": {"az": round(a_az, 1), "dist": round(a_dist, 2), "elev": round(a_elev, 1)},
            "camB": {"az": round(b_az, 1), "dist": round(b_dist, 2), "elev": round(b_elev, 1)},
            "delta": {"d_az": round(d_az, 1), "d_dist": round(d_dist, 2), "d_elev": round(d_elev, 1)},
            "light": light_meta,
        }
        return parts, path_meta

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "scene_prompt": ("STRING", {"default": "", "multiline": True, "forceInput": True}),
                "shot_size": (list(cls.SHOT_SIZES.keys()), {"default": cls.AUTO}),
                "camera_move": (list(cls.CAMERA_MOVES.keys()), {"default": cls.AUTO}),
                "camera_angle": (list(cls.ANGLES.keys()), {"default": cls.AUTO}),
                "lens": (list(cls.LENSES.keys()), {"default": cls.AUTO}),
                "light_time": (list(cls.LIGHT_TIMES.keys()), {"default": cls.AUTO}),
                "light_direction": (list(cls.LIGHT_DIRS.keys()), {"default": cls.AUTO}),
                "light_mood": (list(cls.MOODS.keys()), {"default": cls.AUTO}),
                "framing_guard": ("BOOLEAN", {"default": True}),
                "custom_cinematography": ("STRING", {"default": "", "multiline": False}),
                "stage_3d_json": ("STRING", {"default": "", "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("final_prompt", "shot_summary", "camera_path_json")
    FUNCTION = "direct"
    CATEGORY = CATEGORY

    def direct(
        self,
        scene_prompt: str,
        shot_size: str = AUTO,
        camera_move: str = AUTO,
        camera_angle: str = AUTO,
        lens: str = AUTO,
        light_time: str = AUTO,
        light_direction: str = AUTO,
        light_mood: str = AUTO,
        framing_guard: bool = True,
        custom_cinematography: str = "",
        stage_3d_json: str = "",
    ):
        scene = str(scene_prompt or "").strip()
        parts: list[str] = []
        path_meta: dict = {}

        raw_3d = str(stage_3d_json or "").strip()
        if raw_3d:
            try:
                stage_obj = json.loads(raw_3d)
                if isinstance(stage_obj, dict) and stage_obj.get("active"):
                    parts, path_meta = self._compile_3d_stage(stage_obj)
            except Exception as exc:
                LOGGER.warning("[LTX25StudioShotDirector] invalid stage_3d_json ignored: %s", exc)

        if not parts:
            look = [
                self.SHOT_SIZES.get(shot_size, ""),
                self.ANGLES.get(camera_angle, ""),
                self.LENSES.get(lens, ""),
            ]
            look = [p for p in look if p]
            light = [
                self.LIGHT_TIMES.get(light_time, ""),
                self.LIGHT_DIRS.get(light_direction, ""),
                self.MOODS.get(light_mood, ""),
            ]
            light = [p for p in light if p]
            if look:
                first = ", ".join(look)
                parts.append(first[0].upper() + first[1:] + ".")
            move = self.CAMERA_MOVES.get(camera_move, "")
            if move:
                parts.append(move)
            if light:
                parts.append("Lighting: " + ", ".join(light) + ".")

        if framing_guard:
            parts.append(self.FRAMING_GUARD_TEXT)
        custom = str(custom_cinematography or "").strip()
        if custom:
            parts.append(custom if custom.endswith((".", "!", "?")) else custom + ".")

        path_json = json.dumps(path_meta, ensure_ascii=False) if path_meta else "{}"
        if not parts:
            return (scene, "Shot Director OFF (pass-through)", path_json)

        cine = " ".join(parts)
        final = f"{cine} {scene}".strip()
        summary = f"Shot Director: {cine}"
        LOGGER.info("[LTX25StudioShotDirector] %s", summary)
        return (final, summary, path_json)


class LTX25StudioVoiceLock:
    """Crash-safe wrapper around core LTXVReferenceAudio (speaker identity lock).

    When no usable reference audio is connected (or it is silent) the node passes model/conditioning
    through untouched, so switching the Voice Lock option ON never breaks a render.
    """

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "model": ("MODEL",),
                "positive": ("CONDITIONING",),
                "negative": ("CONDITIONING",),
                "audio_vae": ("VAE",),
                "identity_guidance_scale": ("FLOAT", {"default": 3.0, "min": 0.0, "max": 100.0, "step": 0.01}),
                "start_percent": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.001}),
                "end_percent": ("FLOAT", {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.001}),
            },
            "optional": {
                "reference_audio": ("AUDIO",),
            },
        }

    RETURN_TYPES = ("MODEL", "CONDITIONING", "CONDITIONING")
    RETURN_NAMES = ("model", "positive", "negative")
    FUNCTION = "apply"
    CATEGORY = CATEGORY

    @staticmethod
    def _usable(audio) -> bool:
        if not isinstance(audio, dict):
            return False
        wf = audio.get("waveform")
        if wf is None or not hasattr(wf, "numel") or wf.numel() == 0:
            return False
        try:
            return float(wf.abs().max()) > 1e-4
        except Exception:
            return False

    def apply(
        self,
        model,
        positive,
        negative,
        audio_vae,
        identity_guidance_scale: float = 3.0,
        start_percent: float = 0.0,
        end_percent: float = 1.0,
        reference_audio=None,
    ):
        if float(identity_guidance_scale) <= 0.0 or not self._usable(reference_audio):
            LOGGER.info("[LTX25StudioVoiceLock] no usable reference audio -> pass-through")
            return (model, positive, negative)
        from comfy_extras.nodes_lt import LTXVReferenceAudio  # type: ignore

        res = LTXVReferenceAudio.execute(
            model,
            positive,
            negative,
            reference_audio,
            audio_vae,
            float(identity_guidance_scale),
            float(start_percent),
            float(end_percent),
        )
        out = res.result if hasattr(res, "result") else res
        return (out[0], out[1], out[2])
