# LTX-2.5 Master Studio v1.0 — Beginner-to-Pro User Guide

One clean 1-screen cockpit that never hides pro controls. Beginners stay in the top LED bar; power users unlock full sigma schedules, samplers, dual CFG, CRF, shot cinematography controls, V2V control, AV-Extend multi-shot chaining, Voice Lock, and SeedVR2 pixel upscaling.

---

## Part 1: 3-Minute Setup (Custom Nodes & Gated Model Access)

### 1A. Required & Optional Custom Node Packs
| Pack | Status | Nodes Used |
| :--- | :---: | :--- |
| `ComfyUI-LTX25-Pro-Studio` | **Required** | 19 `LTX25Studio*` controllers + LED cockpit JS |
| `ComfyUI-KJNodes` | **Required** | `LTX2_NAG` |
| `ComfyUI-VideoHelperSuite` | **Required** | `VHS_VideoCombine`, `VHS_LoadVideo` |
| `rgthree-comfy` | **Required** | `Power Lora Loader`, `Fast Groups Bypasser` |
| `comfyui_controlnet_aux` | Optional *(Mode 8, default OFF)* | `DWPreprocessor`, `DepthAnythingV2Preprocessor`, `CannyEdgePreprocessor` |
| `ComfyUI-ReActor` | Optional *(Option A, default OFF)* | `ReActorFaceSwap` (`face_restore_model="none"`) |

### 1B. Gated Model Downloads
LTX-2.5 weights are gated on Hugging Face. Automated downloaders return HTTP 401/403 until you accept the upstream license:

1. Sign in to Hugging Face and click **Agree and Access** on the official `Lightricks/LTX-2.5` model repository (and optional `Lightricks/LTX-2.5-22b-IC-LoRA-Ingredients` if you use Mode 7).
2. Download the core files into your ComfyUI model folders:
   - `models/diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors`
   - `models/text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`
   - `models/vae/ltx-2.5-video-vae-bf16.safetensors`
   - `models/vae/ltx-2.5-audio-vae-bf16.safetensors`
   - `models/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`
   - *(Optional 48fps)* `models/latent_upscale_models/ltx-2.5-latent-temporal-upscaler-x2-bf16-1.0.safetensors`
   - *(Optional Duration Head)* `models/model_patches/ltx-2.5-duration-head-bf16.safetensors`
   - *(Optional Mode 7 Ingredients)* `models/loras/ltx25/ltx-2.5-22b-ic-lora-ingredients-0.9.safetensors` (workflow defaults to `"None (Disabled)"` so fresh installs run Modes 1–6 & 8 with zero errors)
   - *(Optional Option E SeedVR2)* `models/diffusion_models/seedvr2_3b_int8_convrot.safetensors` + `models/vae/seedvr2_ema_vae_fp16.safetensors`
3. Restart ComfyUI. This node pack automatically creates a tiny silent placeholder (`input/ltx25_silence_05s.wav`) so first load produces zero missing-file errors.

---

## Part 2: Beginner Quickstart (Left -> Center -> Right)

1. **Left (`STEP 0`)**: Click one mode card (`T2V` for text-only, `I2V` for 1 photo). Note: in ComfyUI, if the node is unselected, click once to select it and once to trigger an LED card.
2. **Center (`STEP 1`–`STEP 4`)**:
   - Leave `STEP 1` on **`Fast 3st`** (official `3-step` + `euler_ancestral`, sharpest default; switch to `Cinema 8st` for longer dialogue).
   - Type your scene description in `STEP 2a`.
   - For talking scenes, click `Solo 1P` or `Dual 2P` in `STEP 2b`, pick language (`Auto` preserves raw native text directly), and type short natural lines.
   - Optionally adjust camera/framing/lighting in **`STEP 2c` Shot Director** (all `Auto` = untouched prompt pass-through).
   - Pick your ratio in `STEP 3` (match your input image aspect ratio to avoid cropping; use `7s` for 2-person dialogue).
   - Leave `STEP 4a` on **`Stage 2 Crisp`** and `STEP 4b` on **`Native`**.
3. **Click Run** and inspect your clip in `STEP OUT` (`[OUT-2]`). Metadata is saved automatically (`save_metadata=True`).

---

## Part 3: Pro Power-User Controls (Nothing Stripped Out)

### 8 Generation Modes (`[M-4]`)
| Mode | Inputs Required | Best Use |
| :--- | :--- | :--- |
| **1: T2V** | Prompt only | Original shots, 2-person dialogue, action speed ramps |
| **2: I2V** | `[M-1]` Start image | Strongest identity lock from a single still |
| **3: FLF** | `[M-1]` + `[M-3]` | Smooth morph/transition between start and end frames |
| **4: Loop** | `[M-1]` Start image | Seamless start=end loops (pair with `Stage 2+ Ultra 48fps` & Option C) |
| **5: A2V** | `[M-1]` + `[M-A]` audio | Voice-driven lipsync (auto-switches Audio Master to `Ext/A2V`) |
| **6: Multi** | `[M-1]` + `[M-2]` + `[M-3]` | Storyboard keyframes (start / mid / end) |
| **7: Ingredients** | `[M-1]` close-up + `[M-2]` full-body + `[M-3]` setting | Auto-composes official `768x448` grid; Stage 2 refines cleanly at `1536x896` |
| **8: V2V Control** | `[M-V]` video + `[M-V0]` selector (+ optional `[M-1]`) | Motion/structure guidance (`Raw`, `Pose`, `Depth`, `Canny`) |

> **Honest Mode 8 Tip**: In `Raw Motion` mode, keeping `v2v_strength` high (`0.85+`) anchors output strongly to the reference video pixels. Without a Union Control IC-LoRA loaded in `[1-5]`, dark-background `Pose` / `Canny` preprocessor outputs can darken the generated scene; load an LTX IC-LoRA Union Control LoRA in `[1-5]` for full-color motion transfer onto `[M-1]`, or use `Depth (vits, Apache-2.0)` / lower `v2v_strength` (`0.35-0.55`) for `Raw` restyle.

### `[STEP 2c]` 3D Virtual Stage & 3D Light Sphere Director (`LTX25StudioShotDirector`)
- **Zero extra packs, zero extra models, 100% MIT offline Canvas2D**:
  - **Left Panel — 3D Virtual Stage**: Drag **Camera A (Start, emerald)** and **Camera B (End, amber)** around the subject(s) (`Dual 2P` automatically displays 2 figures!). Pick elevation (`Low / Eye / High`), lens (`24 / 35 / 50 / 85mm`), `A=B` lock, or `Reset`. Automatically compiles smooth continuous video trajectory language (orbit, dolly push-in/pull-out, crane rise/drop) and outputs structured `camera_path_json`.
  - **Right Panel — 3D Light Sphere**: Drag the glowing key light orb around the 3D shaded sphere to set azimuth/elevation (camera-relative angle computed automatically), choose temperature presets (`Off / Gold / Studio / Blue / Neon / Candle`), toggle `Rim` backlight, and cycle `Int` (`Soft / Mid / Strong`).
  - **Live Prompt Preview Bar**: Directly beneath both 3D panels, a real-time `📝 Preview:` strip shows the exact cinematography summary being sent into your prompt as you drag or toggle controls.
  - **Classic Dropdowns**: Click `⚙ Lists` to expand all 7 traditional selectors at any time.
- **`framing_guard` *(Default: ON)***: Adds headroom and stable shot-size instructions to prevent gradual zoom drift and clipped heads. Uncheck it if you want intentional zoom drift or untouched pass-through.

### 5-Preset Sigma & CRF Deck (`[STEP 1]`)
- **`Fast 3st` (`CRF 18`, Default · Official Blueprint)**: `3-step Distilled` + **`euler_ancestral`** (`S2 = 0.85, 0.7250, 0.4219, 0.0`) — sharpest textures and fastest baseline.
- **`Cinema 8st` (`CRF 18`)**: Smooth 8-step Stage 2 (`0.85, 0.7875, 0.725, 0.65, 0.5735, 0.5, 0.4219, 0.211, 0.0`) — helpful option for longer multilingual dialogue scenes.
- **`Crisp 6st` (`CRF 14`)**: Higher edge sharpness with minimal input compression for subtle-motion shots.
- **`Action 8st` (`CRF 18`)**: Balanced dynamic-motion schedule for vigorous action and speed ramps.
- **`Pro / Dev`**: Expands all 9 manual widgets (`S1/S2` independent samplers, sigmas, dual video/audio CFG, `img_strength`, and `CRF 0-45`).

### 4-Way Accel / Speech Router (`[STEP 5b]`)
- **`Pure Clean`** *(Default)*: `ChunkFFN` only (Dense attention) — zero sparse token dropping for maximum face/detail and dialogue fidelity.
- **`Balanced`**: `ChunkFFN` + `sol-attn` sparse speed boost (dense protection kept on audio/text).
- **`NAG Pro`**: Activates `LTX2_NAG` negative guidance under distilled `CFG=1.0`.
- **`Pure Native`**: Unpatched base model fallback.

### Multi-Shot AV-Extend (`[OUT-1]` + `[STEP 5c]` + `[Option F]`)
1. Enable `Shot Handoff` (`[OUT-1]`) with a `shot_name` (e.g., `scene01_shot01`). It saves `last.png` and `tail.wav` (48kHz stereo).
2. On the next shot, enable `Continue` (`[STEP 5c]`) with the same `shot_name` to auto-start from `last.png`.
3. Optionally toggle **`[Option F] Voice Lock`** (`LTX25StudioVoiceLock`) ON to inject `tail.wav` into core `LTXVReferenceAudio` so the same speaker voice carries across cuts. If no usable reference audio is present (or it is silent), `Voice Lock` safely passes the render through without crashing.

### Expansion Options A–F (All Default OFF, Zero-Error Lazy)
- **Option A**: Face Lock (`ReActor` with `face_restore_model="none"` + `SmartFaceBlend` anti-ghosting).
- **Option B**: RAFT bidirectional optical-flow deflicker.
- **Option C**: Extra RIFE 4.26 2x interpolation + `LoopSeamMaster`.
- **Option D**: ACE-Step 1.5 Turbo AIO AI background music & external WAV/MP3 mixing.
- **Option E**: SeedVR2 2x pixel super-resolution (`ImageScaleBy 2x` + `1-step` KSampler + `SeedVR2TemporalChunk/Merge`, writes to a dedicated output node so it never breaks the main render).
- **Option F**: `LTX25StudioVoiceLock` (crash-safe wrapper around core `LTXVReferenceAudio`).

---

## Part 4: LTX-2.x Compliance Quick Checklist
- [ ] **Commercial threshold self-check**: Review the official `Lightricks/LTX-2.5` Community License (including its `< $10M` annual revenue threshold for commercial use and any other applicable clauses).
- [ ] **Metadata preserved**: Keep `save_metadata=True` on `[OUT-2]` (and `[E-10]` when using SeedVR2) so generation metadata stays embedded. Do not strip embedded provenance metadata when re-encoding.
- [ ] **AI disclosure captions** (ready-to-copy templates):
  - **EN**: `Generated with AI (LTX-2.5).`
  - **JA**: `AI生成映像（LTX-2.5を使用）。`
  - **KR**: `AI로 생성된 영상입니다 (LTX-2.5 사용).`

### Troubleshooting Tips
- **Audio lipsync or native dialogue sounds cramped**: Use `Cinema 8st`, keep lines concise, choose `Close-Mic Studio` + `None (Clean Voice)`, or try `Pure Clean` in `[STEP 5b]`.
- **Portrait head clipped in `Auto` / `3:4`**: Match `[STEP 3]` aspect ratio to your input image (e.g. `9:16` for tall full-body photos), or turn ON `framing_guard` in `[STEP 2c]`.
- **Want a fast clear preview before the full render**: Select **`Fast 3st`** (`[STEP 1]`) + **`Stage 1 Fast`** (`[STEP 4a]`) to inspect framing and motion cleanly inside `[OUT-2]`, then switch back to `Cinema 8st` + `Stage 2 Crisp` for your final clip. (Mosaic latent preview override was intentionally removed so nothing overlaps Stage 2.)
- **Missing optional LoRA/model**: Keep unused Option groups OFF and leave `#413 ingredients_lora` on `"None (Disabled)"` if you do not use Mode 7.
