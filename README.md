Emoji Maker — Local-first setup

This repository contains the Emoji Maker app: a local-first tool to design and export custom emojis. The goal is to run everything locally (models + inference) and provide an easy Docker-based install for macOS (48 GiB machine recommended).

Supported local components

- Background removal: U2-Net, MODNet, or a lightweight matting model; optionally combine with SAM for better segmentation.
- Image generation: Stable Diffusion (Diffusers) running locally (512×512 recommended). Use quantized/ONNX variants for CPU-only runs.
- Prompt LLM: Small quantized LLM (ggml format) run via `llama.cpp` or `llama-cpp-python` for local prompt generation.

Core tooling & libraries

- Python 3.14  
- PyTorch (with MPS support on Apple Silicon)  
- `diffusers`, `transformers`, `accelerate`, `safetensors`  
- `llama.cpp` or `llama-cpp-python` for local text LLMs  
- `onnxruntime` (optional — for ONNX-optimized models)  
- `Pillow`, `opencv-python` for image I/O and masks

Model files (place in `models/`)

- Background removal: U2-Net or MODNet checkpoint (e.g., `u2net.pth`)  
- Stable Diffusion: `stable-diffusion-1-5.safetensors` (or converted checkpoint) and matching VAE/text-encoder files  
- Prompt LLM: ggml-quantized bin (e.g., `llama-2-7b-q4.bin`) or smaller 3B/1.3B ggml files

Disk & RAM recommendations

- Development / lightweight: 30–60 GiB free disk, 16 GiB RAM (minimum)  
- Recommended: 48 GiB RAM (your machine) and SSD storage for model files and caching

Quick start (Docker)

1. Build the Docker image (will install Python deps and create a workspace):

```bash
docker build -t emoji-maker:local .
```

2. Create `models/` directory and place your model files there (see above).  

3. Run a container mounting models and a local workspace:

```bash
docker run --rm -it \
  -v "$PWD/models":/workspace/models \
  -v "$PWD/data":/workspace/data \
  -p 3000:3000 \
  emoji-maker:local
```

Notes about Docker and macOS GPU/MPS

- MPS acceleration is not available inside Docker containers on macOS in a straightforward, supported way. For best performance on macOS with MPS, run the app in a host Python environment rather than inside Docker. Docker is still useful for isolating dependencies and making installation reproducible — but image-generation with MPS will be faster when run on the host.
- If you have an NVIDIA GPU on a Linux host, prefer a GPU-enabled Docker image with CUDA toolkit and appropriate PyTorch wheel.

Model acquisition

- Stable Diffusion checkpoints and some LLMs require accepting model licences on Hugging Face. Download checkpoints manually and place them into `models/`.
- For quantized ggml LLMs, use community-provided ggml files or convert fp16 checkpoints using `convert` tools in `llama.cpp` following their licensing terms.

Development notes

- Directory layout:
  - `models/` — put model files here (not committed)  
  - `src/` — application source  
  - `data/` — temporary outputs and user files  

- Proposed first sprint: implement drag-and-drop + local background removal + local prompt LLM.  

Security & privacy

- Keep model files and API keys local. Do not call external APIs unless intentionally configured.  

Next steps

- If you want, I can add a `Dockerfile`, `requirements.txt`, and a small FastAPI-based server for image generation that runs locally.  
