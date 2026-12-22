# LTX-2.5 Master Studio — 3D Stage & Light, 8 Modes, 48kHz Audio

**v1.0.0 Release** — Clean 4-column studio rig (`workflows/LTX25_Master_Studio_v1.0.json`, `103 nodes / 13 groups / 188 links`, `0` overlaps, 4 built-in Guide Scrollbooks) powered by **19 modular `LTX25Studio*` controllers**. Ships with a **built-in offline 3D Virtual Stage (Camera A→B) + 3D Light Sphere Director**, **8 one-click modes** (including `Ingredients` & `V2V Control`), **raw multilingual `DialogueDirector`** (zero external translation API), **5-preset Sigma/CRF deck** (`Fast 3st` official `euler_ancestral` default), **`Pure Clean` dense speech clarity default**, **`1.0MP` AutoSize default**, and **open-bottom master video output** (`save_metadata=True` locked). All bonus expansion drawers (**Options A–F**) start safely **OFF**.

![LTX-2.5 Master Studio v1.0](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio/main/assets/banner_ltx25_pro_studio.png)

## Visual Quick-Start (Zero-Error First Run)

![Visual Quick-Start Cheat Sheet](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio/main/assets/showcase_3_visual_quickstart.png)

## What Makes LTX-2.5 Master Studio Different
* **Built-In Offline 3D Virtual Stage & 3D Light Sphere (`[STEP 2c]`):** Drag Camera A→B paths, lens (`24/35/50/85mm`), and elevation (`Low/Eye/High`) on the left, move the glowing key-light orb (6 color temps + `Rim` + intensity) on the right, and inspect the exact live prompt preview strip with `Framing Guard ON` by default. Zero extra packs, CDN calls, or models.
* **Clean 4-Column Layout + Open-Bottom Output:** Live-verified in ComfyUI with zero overlaps (`#210`–`#420` spacing fixed), `Stage 2` neatly tucked below the open-bottom master output, and `Option F` below `Stage 1`.
* **8 Modes Including `Ingredients` & `V2V Control`:** `T2V`, `I2V` (default), `FLF`, `1-Click Loop`, `A2V Lipsync`, `Multi-Keyframe`, **`7: Ingredients`** (auto `768×448` 3-slot grid + `1536×896` Stage 2), and **`8: V2V Control`** (`Raw / Pose / Depth vits Apache-2.0 / Canny`).
* **Raw Multilingual Dialogue (`[STEP 2b]`):** Direct `Off / Solo 1P / Dual 2P / Multi Pro` conversations pass raw native dialogue straight into Gemma 4 with zero external translator API and clean `48kHz` stereo output.
* **5-Preset Sigma/CRF Deck & 4-Way Router:** Default `Fast 3st` (`euler_ancestral` + `CRF 18`) paired with `Pure Clean` (dense speech clarity) — plus `Cinema 8st`, `Crisp 6st`, `Action 8st`, full `Pro / Dev` manual unlock, `Balanced sol-attn`, `NAG Pro`, and `Pure Native`.
* **Multi-Shot Chaining & Optional Options A–F (Default OFF):** `ShotHandoff` + `ContinueLoader` + optional `Option F (Voice Lock)`, plus `Option A (ReActor + SmartFaceBlend, restore: none)`, `Option B (RAFT VideoDeflicker)`, `Option C (Core RIFE 4.26 + LoopSeam)`, `Option D (ACE-Step 1.5 Turbo AIO, MIT)`, and `Option E (SeedVR2 2× Pixel VSR, 1-step + Auto Temporal Chunking)`.

![Clean 4-Column Cockpit & Built-In 3D Director](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio/main/assets/showcase_1_cockpit_and_3d_director.png)

![Mode 7 Ingredients & Dual 2P Native 48kHz Dialogue](https://raw.githubusercontent.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio/main/assets/showcase_2_modes_dialogue_options.png)

## Installation & Models
* **1-Click Install (ComfyUI-Manager / Registry):** Search **`ComfyUI LTX-2.5 Pro Studio`** or run `comfy node install comfyui-ltx25-pro-studio`, drop [`LTX25_Master_Studio_v1.0.json`](https://github.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio/blob/main/workflows/LTX25_Master_Studio_v1.0.json) into ComfyUI, and click **`Install Missing Custom Nodes`**.
* **Required Packs (4):** `ComfyUI-LTX25-Pro-Studio`, `ComfyUI-KJNodes`, `ComfyUI-VideoHelperSuite`, `rgthree-comfy`.
* **Optional Packs (2):** `comfyui_controlnet_aux` (Mode 8 V2V, `Depth vits` Apache-2.0) and `ComfyUI-ReActor` (Option A, face restore set to `none`).
* **Fresh-Install Safe Defaults:** Automatically creates `ltx25_silence_05s.wav` for zero-warning audio loading, and defaults `#413` `ingredients_lora` to **`None (Disabled)`**.
* **Gated Upstream Models:** Accept the upstream license on [`Lightricks/LTX-2.5`](https://huggingface.co/Lightricks/LTX-2.5) (plus optional `IC-LoRA` repos if using Mode 7) before downloading. All loaders carry verified `properties.models` links.

## License & User Responsibility Notice
This package ships **MIT-licensed code and workflow JSON only** — zero model weights, LoRAs, or third-party binaries are bundled. Upstream `LTX-2.5` weights are governed by the **LTX-2.x Community License** (see `NOTICE` and `THIRD_PARTY.md`). Users are **solely responsible for reviewing and complying with applicable license terms, AI-content disclosure rules, and local regulations**.

Full docs & MIT License: https://github.com/kama0630-cmyk/ComfyUI-LTX25-Pro-Studio

---

### Official Gallery & Community - Kama Pro Studio
* **Official 2K Artbook Gallery:** https://kama0630-cmyk.github.io/
* **X:** https://x.com/kamaprostudio | **Instagram:** https://www.instagram.com/kamaprostudio | **Pinterest:** https://www.pinterest.com/kamaprostudio
* **Optional Support:** https://ko-fi.com/kamaprostudio
