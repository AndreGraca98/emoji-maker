FROM python:3.14-slim AS builder

WORKDIR /app

# Install build deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    ca-certificates \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy project and install into a venv so final image can be slim
COPY pyproject.toml pyproject.toml
COPY src/ src/
COPY plans/ plans/
COPY README.md README.md

RUN python -m venv /opt/venv \
    && /opt/venv/bin/python -m pip install --upgrade pip setuptools wheel \
    && /opt/venv/bin/python -m pip install -e .

FROM python:3.14-slim
WORKDIR /app

# Runtime deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    libmagic1 \
    ca-certificates \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy virtualenv from builder
COPY --from=builder /opt/venv /opt/venv

# Put venv binaries on PATH
ENV PATH="/opt/venv/bin:$PATH"

# Copy app source (read-only in container)
COPY src/ src/
COPY plans/ plans/
COPY README.md README.md

EXPOSE 3000

# Default: run with uv if available, otherwise uvicorn
CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "3000"]
