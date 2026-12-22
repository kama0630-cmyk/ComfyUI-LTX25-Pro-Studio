# ComfyUI-LTX25-Pro-Studio

Clean 1-screen top-centralized LED cockpit and **19 modular studio controllers** for **LTX-2.5** hybrid video + 48kHz stereo audio workflows in ComfyUI.

![LTX-2.5 Master Studio v1.0](assets/banner_ltx25_pro_studio.png)

- **Beginner-friendly**: 1-click presets, 8 mode cards, auto aspect/frame snapping (`64px` / `8k+1`), automatic silent placeholder (`ltx25_silence_05s.wav`), fresh-install-safe optional LoRA fallback (`None (Disabled)`), and a step-by-step [USER_GUIDE.md](USER_GUIDE.md).
- **Pro-grade depth (zero stripped features)**: Built-in **Interactive 3D Virtual Stage (Camera A→B trajectory) + 3D Light Sphere Director** (`camera_path_json` output, zero extra packs or models), 5-preset Stage 2 sigma & CRF deck (**`Fast 3st / Official 3-Step euler_ancestral` default**, `Cinema 8st`, `Crisp 6st`, `Action 8st`, full `Pro / Dev` manual unlock), independent S1/S2 samplers, dual `LTXVCropGuides`, 4-way Lazy Accel/Speech Router (**`Pure Clean` Dense default**, `Balanced sol-attn`, `NAG Pro`, `Pure Native`), `1.0MP` AutoSize default, 8 modes including `Ingredients` and `V2V Control` (`Raw / Pose / Depth vits Apache-2.0 / Canny`), raw multilingual `DialogueDirector`, AV-Extend multi-shot `ShotHandoff` + `ContinueLoader` + optional `Voice Lock`, and optional **SeedVR2 2x Pixel VSR** (`1-step` + `Auto Temporal Chunking`).

## Clean 4-Column Cockpit & Built-In 3D Director

![Clean 4-Column Cockpit & Built-In 3D Director](assets/showcase_1_cockpit_and_3d_director.png)

## Real LTX-2.5 Outputs & Visual Quick-Start

![Mode 7 Ingredients & Dual 2P Native 48kHz Dialogue](assets/showcase_2_modes_dialogue_options.png)

![Visual Quick-Start Cheat Sheet](assets/showcase_3_visual_quickstart.png)

## Included Workflow
- `workflows/LTX25_Master_Studio_v1.0.json` — **103 nodes · 13 groups · 188 links** (`0` overlaps, `save_metadata=True` locked, 4-column layout with Stage 2 tucked below the open-bottom master video output and Option F below Stage 1).

## Installation & Custom Node Dependencies

Install this pack via **ComfyUI-Manager** (or `git clone` into `ComfyUI/custom_nodes/`), then ensure the required community packs are installed:

| Custom Node Pack | Repository | Required? | Purpose |
| :--- | :--- | :---: | :--- |
| **ComfyUI-LTX25-Pro-Studio** | `kama0630-cmyk/ComfyUI-LTX25-Pro-Studio` | **Yes** | 19 studio controllers & LED cockpit UI |
| **ComfyUI-KJNodes** | https://github.com/kijai/ComfyUI-KJNodes | **Yes** | `LTX2_NAG` (distilled negative control) |
| **ComfyUI-VideoHelperSuite** | https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite | **Yes** | `VHS_VideoCombine` (`save_metadata=True`) & `VHS_LoadVideo` |
| **rgthree-comfy** | https://github.com/rgthree/rgthree-comfy | **Yes** | `Power Lora Loader` & `Fast Groups Bypasser` |
| **comfyui_controlnet_aux** | https://github.com/Fannovel16/comfyui_controlnet_aux | Optional *(Mode 8)* | `DWPreprocessor`, `DepthAnythingV2Preprocessor`, `CannyEdgePreprocessor` (default OFF) |
| **ComfyUI-ReActor** | https://github.com/Gourieff/ComfyUI-ReActor | Optional *(Option A)* | `ReActorFaceSwap` with face restoration set to `none` (default OFF) |

## Quick Links
- **[USER_GUIDE.md](USER_GUIDE.md)** — 3-minute gated HF setup, beginner quickstart, full pro reference, and compliance checklist.
- **[THIRD_PARTY.md](THIRD_PARTY.md)** — Upstream models, custom node packs & license references.
- **[NOTICE](NOTICE)** — Upstream LTX-2.x license pointer & redistribution notice.
- **[LICENSE](LICENSE)** — MIT License (code & workflow JSON only; zero model weights bundled).

## License & User Responsibility Notice
This package ships **MIT-licensed Python/JS code and workflow JSON only**. No model weights, LoRAs, or third-party binaries are bundled. Users download upstream models (including `LTX-2.5`, optional `Ingredients IC-LoRA`, optional `SeedVR2`, and optional `[Option A] ReActor` / `inswapper_128.onnx`) directly from their upstream sources and are **solely responsible for reviewing and complying with applicable license terms and local regulations**.

---

## Official Gallery & Community - Kama Pro Studio
> 🏛️ **Official 2K Artbook Gallery:** Browse and download 2K visual artbooks and wallpapers directly at [**kama0630-cmyk.github.io**](https://kama0630-cmyk.github.io/)
>
> 📣 **Follow Updates:** [**@kamaprostudio**](https://x.com/kamaprostudio) on X · [Instagram](https://www.instagram.com/kamaprostudio) · [Pinterest](https://www.pinterest.com/kamaprostudio)  
> ☕ **Optional Support:** If these open-source workflows save you time, you can optionally support the studio at [**ko-fi.com/kamaprostudio**](https://ko-fi.com/kamaprostudio).
