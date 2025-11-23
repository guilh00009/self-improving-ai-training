# GPU Requirements and Deployment Guide

## Critical: Current System Limitations

**⚠️ This system REQUIRES GPU with 24GB+ VRAM for training**

Current environment:
- GPU: NOT AVAILABLE
- RAM: 7.7GB (insufficient for full training)
- CPU: 2 cores (slower than GPU training)

**Status**: Infrastructure ready, but **training cannot execute in current environment**.

## Hardware Requirements

### Minimum Specification
- GPU: NVIDIA with 24GB VRAM (e.g., RTX 4090, A100-40GB)
- System RAM: 64GB
- Storage: 100GB SSD
- CPU: 8+ cores

### Recommended Specification
- GPU: NVIDIA A100-80GB or RTX 6000
- System RAM: 128GB
- Storage: 500GB NVMe SSD
- CPU: 16+ cores

### Budget-Friendly Options
- GPU: RTX 4090 (24GB) - ~$1,500-2,000
- GPU: RTX 6000 Ada (48GB) - ~$4,000-5,000
- Cloud: AWS p4d.24xlarge (8x A100) - $32/hour

## Software Requirements

- **Python**: 3.9+
- **CUDA**: 11.8+ (or 12.x for newer GPUs)
- **cuDNN**: 8.6+
- **PyTorch**: 2.0+

### Installation for GPU Environment

```bash
# PyTorch with CUDA 12
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Additional GPU-optimized packages
pip install .[gpu]
```

## Memory Requirements by Batch Size

| Batch Size | GPU Memory | System RAM | Estimated Training Time |
|-----------|-----------|-----------|------------------------|
| 2         | 18GB      | 32GB      | 8-10 hours             |
| 4         | 22GB      | 48GB      | 6-8 hours              |
| 8         | 28GB+     | 64GB+     | 4-6 hours              |
| 16        | 48GB+     | 128GB     | 2-3 hours              |

## Deployment Checklist

- [ ] GPU driver installed and verified
- [ ] CUDA toolkit installed (nvidia-smi shows CUDA version)
- [ ] PyTorch can detect GPU (torch.cuda.is_available() returns True)
- [ ] Sufficient free GPU memory (24GB+ unoccupied)
- [ ] System RAM available (matching batch size requirements)
- [ ] Network connectivity for model downloads

## Monitoring GPU Usage

```bash
# Real-time GPU monitoring
nvidia-smi -l 1

# Specific process monitoring
nvidia-smi dmon

# Check GPU memory
nvidia-smi --query-gpu=memory.used,memory.free --format=csv
```

## Common Issues

### "CUDA out of memory"
- Reduce batch size in config.yaml
- Use gradient accumulation (built-in support)
- Use mixed precision training (enabled by default)

### "GPU not detected"
- Verify nvidia-smi works
- Check PyTorch installation: `python -c "import torch; print(torch.cuda.is_available())"`
- Update GPU drivers to latest version

### Slow training on GPU
- Monitor GPU utilization with nvidia-smi
- Ensure batch size is large enough (minimum 4)
- Check for CPU bottleneck in data loading (adjust num_workers)

## Cost Analysis (AWS Pricing Example)

| Instance | Cost/Hour | Hours/Cycle | Cost/Cycle |
|----------|-----------|------------|-----------|
| p3.2xlarge (1x V100) | $3.06 | 12 | $36.72 |
| p4d.24xlarge (8x A100) | $32.77 | 4 | $131.08 |
| RTX 4090 (owned) | - | 6-8 | Electricity only |

## Next Steps

1. Provision GPU environment (cloud or on-premises)
2. Install CUDA and cuDNN
3. Run `validate_environment.py` to verify setup
4. Start training with `python train.py`
5. Monitor with TensorBoard: `tensorboard --logdir logs/tensorboard`