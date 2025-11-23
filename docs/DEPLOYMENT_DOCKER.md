# Docker Deployment Guide

## GPU Docker Environment

### Build Docker Image

```dockerfile
# Dockerfile
FROM nvidia/cuda:12.1.1-runtime-ubuntu22.04

WORKDIR /app/self_improving_ai_2153

# Install Python and dependencies
RUN apt-get update && apt-get install -y python3.10 python3-pip

# Copy project
COPY . .

# Install Python packages
RUN pip install -r requirements.txt
RUN pip install .[gpu]

# Create necessary directories
RUN mkdir -p logs checkpoints data/{raw,processed}

ENTRYPOINT ["python", "train.py"]
```

### Build and Run

```bash
# Build image
docker build -t self-improving-ai:latest .

# Run training with GPU
docker run --gpus all \
  -v $(pwd)/checkpoints:/app/self_improving_ai_2153/checkpoints \
  -v $(pwd)/logs:/app/self_improving_ai_2153/logs \
  -v $(pwd)/data:/app/self_improving_ai_2153/data \
  self-improving-ai:latest
```

### Docker Compose Setup

```yaml
# docker-compose.yml
version: '3.8'

services:
  training:
    build: .
    image: self-improving-ai:latest
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - CUDA_VISIBLE_DEVICES=0
      - BATCH_SIZE=4
      - MAX_INTERACTIONS=150
    volumes:
      - ./checkpoints:/app/self_improving_ai_2153/checkpoints
      - ./logs:/app/self_improving_ai_2153/logs
      - ./data:/app/self_improving_ai_2153/data
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

Run with: `docker-compose up`

## Cloud Deployment

### AWS EC2 with GPU

```bash
# Launch p4d.24xlarge instance with Deep Learning AMI

# SSH into instance
ssh -i key.pem ec2-user@instance-ip

# Clone and setup
git clone <repo-url>
cd self_improving_ai_2153

# Activate conda environment (Deep Learning AMI includes it)
source activate pytorch

# Install and run
pip install -r requirements.txt
python validate_environment.py
python train.py
```

### Google Cloud AI Platform

```bash
# Create compute instance
gcloud compute instances create ml-gpu \
  --image-family=torch-gpu \
  --image-project=deeplearning-platform-release \
  --machine-type=n1-standard-16 \
  --accelerator=type=nvidia-tesla-a100,count=2
```

## Kubernetes Deployment

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: ml-training
spec:
  template:
    spec:
      containers:
      - name: training
        image: self-improving-ai:latest
        resources:
          limits:
            nvidia.com/gpu: 2
        volumeMounts:
        - name: checkpoints
          mountPath: /app/self_improving_ai_2153/checkpoints
      volumes:
      - name: checkpoints
        persistentVolumeClaim:
          claimName: ml-storage
      restartPolicy: Never
```

## Monitoring

### TensorBoard
```bash
tensorboard --logdir logs/tensorboard --host 0.0.0.0 --port 6006
```

### Weights & Biases
```bash
# Set WANDB_ENABLED=True in config or environment
# Run training - metrics automatically tracked
```