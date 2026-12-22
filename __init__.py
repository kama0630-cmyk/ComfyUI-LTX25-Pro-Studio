"""ComfyUI-LTX25-Pro-Studio custom node pack.

Provides 19 studio controllers and an LED cockpit UI for LTX-2.5 hybrid workflows:
T2V / I2V / FLF / 1-Click Loop / A2V Audio Lipsync / Multi-Keyframe Guide /
Ingredients (Char+Setting Sheet) / V2V Control (Pose/Depth/Canny/Motion) /
Native 2x Spatial + 2x Temporal (48fps) Upscale / 5-Preset Sigma & CRF Deck /
3-Layer Anti-Flicker / 48kHz Audio Master / SmartFaceBlend / ShotHandoff & Continue /
SeedVR2 Optional 2x VSR.
"""

import logging
import os
import wave

_LOGGER = logging.getLogger("LTX25ProStudio")


def _ensure_silent_wav() -> None:
    """Create a tiny 0.5s 48kHz stereo silent WAV in ComfyUI/input so fresh installs never hit 404."""
    try:
        import folder_paths  # type: ignore

        in_dir = folder_paths.get_input_directory()
        if not in_dir or not os.path.isdir(in_dir):
            return
        wav_path = os.path.join(in_dir, "ltx25_silence_05s.wav")
        if os.path.exists(wav_path):
            return
        sr = 48000
        n_frames = sr // 2  # 0.5 seconds
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(b"\x00\x00\x00\x00" * n_frames)
    except Exception as exc:
        _LOGGER.debug("[LTX25ProStudio] Silent WAV bootstrap skipped: %s", exc)


_ensure_silent_wav()

from .studio_controllers import (
    LTX25StudioAccelRouter,
    LTX25StudioAudioLatentRouter,
    LTX25StudioAudioMaster,
    LTX25StudioAutoSize,
    LTX25StudioContinueLoader,
    LTX25StudioDialogueDirector,
    LTX25StudioGuideBuilder,
    LTX25StudioIngredientSheet,
    LTX25StudioKeyframePrep,
    LTX25StudioLoopSeamMaster,
    LTX25StudioPresetDeck,
    LTX25StudioShotDirector,
    LTX25StudioShotHandoff,
    LTX25StudioSmartFaceBlend,
    LTX25StudioStageRouter,
    LTX25StudioTemporalDeflicker,
    LTX25StudioV2VControl,
    LTX25StudioVoiceLock,
    LTX25StudioVRAMCleanup,
)

NODE_CLASS_MAPPINGS = {
    "LTX25StudioAutoSize": LTX25StudioAutoSize,
    "LTX25StudioDialogueDirector": LTX25StudioDialogueDirector,
    "LTX25StudioPresetDeck": LTX25StudioPresetDeck,
    "LTX25StudioKeyframePrep": LTX25StudioKeyframePrep,
    "LTX25StudioGuideBuilder": LTX25StudioGuideBuilder,
    "LTX25StudioIngredientSheet": LTX25StudioIngredientSheet,
    "LTX25StudioV2VControl": LTX25StudioV2VControl,
    "LTX25StudioContinueLoader": LTX25StudioContinueLoader,
    "LTX25StudioShotDirector": LTX25StudioShotDirector,
    "LTX25StudioVoiceLock": LTX25StudioVoiceLock,
    "LTX25StudioAudioLatentRouter": LTX25StudioAudioLatentRouter,
    "LTX25StudioAccelRouter": LTX25StudioAccelRouter,
    "LTX25StudioStageRouter": LTX25StudioStageRouter,
    "LTX25StudioTemporalDeflicker": LTX25StudioTemporalDeflicker,
    "LTX25StudioAudioMaster": LTX25StudioAudioMaster,
    "LTX25StudioSmartFaceBlend": LTX25StudioSmartFaceBlend,
    "LTX25StudioLoopSeamMaster": LTX25StudioLoopSeamMaster,
    "LTX25StudioShotHandoff": LTX25StudioShotHandoff,
    "LTX25StudioVRAMCleanup": LTX25StudioVRAMCleanup,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LTX25StudioAutoSize": "LTX-2.5 Studio Auto Size (64px / 8k+1)",
    "LTX25StudioDialogueDirector": "LTX-2.5 Studio Dialogue & Voice Director (Solo/Dual/Pro)",
    "LTX25StudioPresetDeck": "LTX-2.5 Studio Preset Deck (5-Sigma / CRF)",
    "LTX25StudioKeyframePrep": "LTX-2.5 Studio Keyframe Prep (8 Modes)",
    "LTX25StudioGuideBuilder": "LTX-2.5 Studio Guide Builder (FLF/Loop/Mid/Ing/V2V)",
    "LTX25StudioIngredientSheet": "LTX-2.5 Studio Ingredient Sheet (Char+Setting)",
    "LTX25StudioV2VControl": "LTX-2.5 Studio V2V Control (Lazy Pose/Depth/Canny)",
    "LTX25StudioContinueLoader": "LTX-2.5 Studio Continue Loader (AV-Extend)",
    "LTX25StudioShotDirector": "LTX-2.5 Studio Shot Director (Camera / Framing / Light)",
    "LTX25StudioVoiceLock": "LTX-2.5 Studio Voice Lock (Safe Reference Audio)",
    "LTX25StudioAudioLatentRouter": "LTX-2.5 Studio Audio Latent Router (A2V)",
    "LTX25StudioAccelRouter": "LTX-2.5 Studio Accel Router (Lazy 4-Way)",
    "LTX25StudioStageRouter": "LTX-2.5 Studio Stage Router (Lazy 3-Way)",
    "LTX25StudioTemporalDeflicker": "LTX-2.5 Studio Temporal Deflicker (Anti-Pulse)",
    "LTX25StudioAudioMaster": "LTX-2.5 Studio Audio Master (48kHz Mix)",
    "LTX25StudioSmartFaceBlend": "LTX-2.5 Studio Smart Face Blend",
    "LTX25StudioLoopSeamMaster": "LTX-2.5 Studio Loop Seam Master",
    "LTX25StudioShotHandoff": "LTX-2.5 Studio Shot Handoff (+48kHz Tail)",
    "LTX25StudioVRAMCleanup": "LTX-2.5 Studio VRAM Cleanup",
}

WEB_DIRECTORY = "./web"

__all__ = [
    "NODE_CLASS_MAPPINGS",
    "NODE_DISPLAY_NAME_MAPPINGS",
    "WEB_DIRECTORY",
]
