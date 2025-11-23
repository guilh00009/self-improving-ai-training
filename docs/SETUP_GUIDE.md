# Setup Guide

## Local Development Setup

### Prerequisites
- Python 3.8+
- pip or conda
- Git

### Step 1: Clone Repository
```bash
cd /app/self_improving_ai_2153
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### Step 3: Install Dependencies
```bash
# CPU setup
pip install -r requirements.txt

# GPU setup (recommended)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
pip install .[gpu]
```

### Step 4: Configure Environment
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your preferred editor
```

### Step 5: Validate Installation
```bash
python validate_environment.py
```

## GPU Setup

### NVIDIA GPU Drivers
```bash
# Check current driver
nvidia-smi

# If not installed, download from: nvidia.com/Download/driverDetails.aspx
```

### CUDA Toolkit
```bash
# Verify CUDA installation
nvcc --version

# If missing, download from: developer.nvidia.com/cuda-downloads
```

### Verification
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA version: {torch.version.cuda}")
print(f"GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")
```

## Project Configuration

### Main Config File
Edit `config/config.yaml`:
```yaml
models:
  samful_id: Guilherme34/Samful
  nanochat_id: Guilherme34/nanochat-retrained-pytorch-duplicated
  ui_tars_id: ByteDance-Seed/UI-TARS-1.5-7B

training:
  batch_size: 4
  learning_rate: 0.0002
  num_epochs: 3
  max_interactions_per_cycle: 150
```

### Environment Variables
Create `.env` file with: