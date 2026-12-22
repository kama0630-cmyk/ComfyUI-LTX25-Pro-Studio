# Third-Party Models & Nodes Notice

`ComfyUI-LTX25-Pro-Studio` contains **only MIT-licensed controller code and workflow JSON**. It does **not** bundle, host, or redistribute any model weights or third-party node code.

All upstream components listed below are fetched directly by the end user from their original publishers. **By downloading and running any upstream model or optional node, you are solely responsible for reviewing and complying with its license terms, acceptable-use policy, attribution duties, and any applicable regional restrictions for your own environment and use case.**

| Component | Upstream Source / Role | License Reference | Default State |
| :--- | :--- | :--- | :--- |
| **LTX-2.5 22B Distilled / VAEs / Upscalers / Duration Head** | `Lightricks/LTX-2.5` (Hugging Face, gated) | LTX-2.x Community License (review upstream terms) | Core (user-downloaded) |
| **LTX-2.5 IC-LoRA Ingredients** | `Lightricks/LTX-2.5-22b-IC-LoRA-Ingredients` (gated) | LTX-2.x Community License (review upstream terms) | Mode 7 optional (`None` default) |
| **Gemma 4 12B Projection** | `Lightricks/LTX-2.5` text encoder | Upstream Gemma / LTX-2.x terms | Core (user-downloaded) |
| **ComfyUI-KJNodes** | `kijai/ComfyUI-KJNodes` (`LTX2_NAG`) | GPL-3.0 | Required (user-installed) |
| **ComfyUI-VideoHelperSuite** | `Kosinkadink/ComfyUI-VideoHelperSuite` (`VHS_VideoCombine`, `VHS_LoadVideo`) | GPL-3.0 | Required (user-installed) |
| **rgthree-comfy** | `rgthree/rgthree-comfy` (`Power Lora Loader`, `Fast Groups Bypasser`) | MIT License | Required (user-installed) |
| **comfyui_controlnet_aux** | `Fannovel16/comfyui_controlnet_aux` (`DWPreprocessor`, `DepthAnythingV2Preprocessor` **Small `vits`**, `CannyEdgePreprocessor`) | Apache-2.0 (`vits` commercial-safe) | Mode 8 optional (default OFF) |
| **ACE-Step 1.5 Turbo AIO** | `Comfy-Org/ace_step_1.5_ComfyUI_files` | MIT License | Option D (default OFF) |
| **RAFT Large Optical Flow** | `Comfy-Org/void-model` | Upstream torchvision / RAFT terms | Option B (default OFF) |
| **RIFE v4.26** | `Comfy-Org/frame_interpolation` | MIT License | Option C (default OFF) |
| **SeedVR2 3B INT8 + EMA VAE** | `Comfy-Org/SeedVR2` | Apache-2.0 | Option E (default OFF) |
| **ReActor (`inswapper_128.onnx`)** | `Gourieff/ComfyUI-ReActor` (optional community node) | Upstream ReActor / InsightFace non-commercial terms (`face_restore_model` set to `none`) | Option A (default OFF) |
