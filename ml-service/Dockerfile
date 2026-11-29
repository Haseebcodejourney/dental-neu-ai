# FastAPI ML service (optional on Contabo). YOLO .pt weights are NOT in git —
# mount or copy models/dental-yolo.pt onto the server separately.
FROM python:3.11-slim

# OpenCV / Ultralytics need these shared libs (slim image lacks them).
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        libglib2.0-0 \
        libgl1 \
        libxcb1 \
        libsm6 \
        libxext6 \
        libxrender1 \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    # Prefer CPU wheels when Contabo has no GPU
    YOLO_MODEL_PATH=./models/dental-yolo.pt

COPY requirements.txt .
# CPU torch first so ultralytics does not pull multi-GB CUDA packages.
RUN pip install --no-cache-dir torch torchvision --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY rag ./rag
COPY data ./data

# models/ may be empty in the image; bind-mount weights at runtime
RUN mkdir -p models

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
