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
