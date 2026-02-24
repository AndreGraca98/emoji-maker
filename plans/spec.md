# Emoji Maker - Project Plan

This document outlines milestones, features, and acceptance criteria for the Emoji Maker app. Tick items below as you complete them.

## Goals

- Create a lightweight app to design and export custom emojis.
- Provide an easy drag-and-drop workflow for removing backgrounds from user images.
- Offer lightweight on-device / low-cost image generation for emoji creation.
- Use a small LLM to generate high-quality prompts for the image-generation model.

## Milestones & Checklist

- [ ] Define project scope, target platforms (web / desktop / mobile), and tech stack
- [ ] Design UI/UX and create wireframes / prototype
- [ ] Implement drag-and-drop image input component
- [ ] Implement background removal pipeline (primary service integration)
- [ ] Implement local/offline background removal fallback
- [ ] Integrate lightweight image-generation model (on-device or server-hosted)
- [ ] Integrate lightweight prompt-generation LLM (for crafting image prompts)
- [ ] Build prompt editor with presets and manual editing
- [ ] Add image post-processing (resize, crop, padding, emoji-size presets)
- [ ] Export functionality (PNG with transparent background, SVG export where possible, ICO/ICNS)
- [ ] Implement user settings, history, and local storage sync (optional cloud)
- [ ] Accessibility and internationalization checks
- [ ] Privacy, cost, and security review (data handling, API keys, rate limits)
- [ ] Add automated tests and CI for core flows (background removal, prompt generation, exports)
- [ ] Create user docs, README, and developer guide
- [ ] Package and distribution (web deploy or desktop app bundling)

## Feature details and acceptance criteria

- Drag-and-drop input
  - [ ] Users can drop an image file into the app and preview it.
  - [ ] Basic metadata shown (size, type, dimensions).

- Background removal
  - [ ] Primary: Integrate a reliable background removal API (e.g., remove.bg, BackgroundRemover) with transparent output.
  - [ ] Fallback: Provide an offline/local model option (e.g., U2-Net or MODNet) where feasible.
  - [ ] Acceptance: Output is PNG with alpha channel; user can toggle/refine mask.

- Image-generation LLM
  - [ ] Choose a lightweight model suitable for emoji-style outputs (options: optimized Stable Diffusion variant hosted server-side, tiny on-device diffusion models, or third-party API with small models).
  - [ ] Acceptance: Generate 512x512 (or emoji-size) images matching prompt, under usable latency for interactive use.

- Prompt-generation LLM
  - [ ] Select a small text LLM (e.g., quantized Llama-family model, or a small hosted model) to expand user ideas into high-quality prompts.
  - [ ] Acceptance: The generator produces concise prompts tailored to emoji-style output and allows user editing.

- Integration flow
  - [ ] Prompt LLM creates candidate prompts → Image LLM generates images → User selects/refines → Background removed / edited as needed → Export.

## Technical considerations

- Runtime & Python
  - Target Python 3.14 for development and production runtime.

- Model choices
  - Keep models small and optionally server-hosted to avoid heavy client requirements.
  - Investigate quantized LLMs (e.g., 4-bit) for on-device prompt generation with `llama.cpp` or similar runtimes.

- Costs & privacy
  - Prefer local processing for sensitive images; document any cloud APIs used and how keys are stored.

- Performance
  - Aim for sub-5s response for background removal and sub-15s for image generation on the target deployment.

## Next steps (first sprint)

1. Finalize scope and target platform.  
2. Create simple wireframe for main flow (drop → prompt → generate → refine → export).  
3. Implement drag-and-drop + basic preview + single-call background removal integration.  

## Notes / Links

- Consider libraries and tooling: `react-dropzone` (web), Electron for desktop, `u2net`/`modnet` for local mask extraction, `diffusers` or hosted small SD checkpoints for generation, and `llama.cpp`/quantized LLMs for prompt generation.  

---
_Tick the checkboxes above as you complete items. If you'd like, I can break any checklist item into a detailed implementation plan and start implementing the first sprint._

## Model acquisition & download instructions

Below are recommended model sources, typical filenames to place in `models/`, and quick commands to download or prepare them. Note: many models (Stable Diffusion, Llama 2) require accepting licenses on Hugging Face before download.

- Background removal
  - U2-Net (general matting): <https://github.com/xuebinqin/U-2-Net> — checkpoint: `u2net.pth` (~50–200 MiB). Follow repo README for download link.
  - MODNet (portrait matting): <https://github.com/ZHKKKe/MODNet> — checkpoint per repo (small).
  - Segment Anything (SAM, optional): <https://github.com/facebookresearch/segment-anything> — use ViT-B checkpoint for a smaller model (~1–1.5 GiB).

- Image generation (Stable Diffusion)
  - Recommended: Stable Diffusion v1.5 (runwayml/stable-diffusion-v1-5) on Hugging Face: <https://huggingface.co/runwayml/stable-diffusion-v1-5>
  - Typical files to put in `models/stable-diffusion/`: `model.safetensors` (or `model.ckpt`), `vae.safetensors`, `text_encoder/`, `tokenizer/` (total ~4–8 GiB depending on format).

- Prompt-generation LLMs (text)
  - Llama 2 7B (good balance) — HF id: `meta-llama/Llama-2-7b-hf` (accept license). FP16 is large; prefer ggml-quantized versions for local use.
  - Smaller alternatives: Llama-family 3B or 1.3B, or `gpt4all` community bundles (ggml) for easy local use.
  - Typical ggml filenames: `llama-2-7b-q4_0.bin` or `gpt4all-lora-q4.bin` placed in `models/llm/` (~3–6 GiB for quantized 7B; smaller for 3B/1.3B).

- Quantized LLM tooling
  - `llama.cpp`: <https://github.com/ggerganov/llama.cpp> — conversion tools and runtimes for ggml formats.
  - `llama-cpp-python` for Python bindings to run ggml models easily.

Quick Hugging Face CLI steps

1. Install and login:

```bash
pip install huggingface_hub
huggingface-cli login
```

1. Create `models/` and download (example for SD repo, requires HF account + license acceptance):

```bash
mkdir -p models/stable-diffusion
cd models/stable-diffusion
git lfs install
git clone https://huggingface.co/runwayml/stable-diffusion-v1-5 .
```

1. For ggml LLMs, either download community ggml files from HF (search for `ggml` builds) or convert an HF fp16 checkpoint to ggml using `llama.cpp` conversion tools.

Automation option

- I can add `scripts/download_models.sh` to automate HF login checks and download the exact model files you choose (I will not include credentials). Tell me which SD variant and which LLM size you want targeted (recommended: `runwayml/stable-diffusion-v1-5` + `llama-2-7b` quantized), and I will scaffold the script.

Licensing & storage notes

- Many model checkpoints require agreeing to licenses on Hugging Face — ensure you accept them before automated scripts attempt downloads.  
- Prefer `safetensors` when available.  
- Keep model files in `models/` (add to `.gitignore`) and ensure you have sufficient disk (30–60 GiB recommended for development with SD + LLMs).
