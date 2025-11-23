# Configuration Guide

## config.yaml Reference

### Models Section
```yaml
models:
  samful_id: Guilherme34/Samful
  nanochat_id: Guilherme34/nanochat-retrained-pytorch-duplicated
  ui_tars_id: ByteDance-Seed/UI-TARS-1.5-7B
```

Specify HuggingFace model IDs for:
- **samful_id**: Primary conversational model
- **nanochat_id**: Secondary/comparison model
- **ui_tars_id**: UI grounding reference model

### Training Section
```yaml
training:
  batch_size: 4              # Adjust based on GPU memory
  learning_rate: 0.0002      # LoRA learning rate
  num_epochs: 3              # Training epochs per phase
  max_interactions_per_cycle: 150  # Stop condition
  lora_r: 8                  # LoRA rank
  lora_alpha: 16             # LoRA scaling
```

**Batch Size Tuning:**
- 24GB GPU: 4-8
- 48GB GPU: 8-16
- 80GB GPU: 16-32

### Resources Section
```yaml
resources:
  max_gpu_memory_gb: 24      # GPU memory target
  max_ram_usage_gb: 8        # System RAM limit
  device: auto               # auto|cuda|cpu
```

### Browser Section
```yaml
browser:
  headless: true             # Run without GUI
  timeout_sec: 30            # Action timeout
  max_depth: 5               # Navigation depth limit
  whitelisted_domains:       # Allowed domains
    - example.com
    - github.com
```

**Security Tip:** Only add trusted domains to whitelist

### Data Section
```yaml
data:
  raw_data_dir: ./data/raw
  processed_data_dir: ./data/processed
  synthetic_dataset_dir: ./data/synthetic_ui_dataset
  checkpoint_dir: ./checkpoints
```

### Logging Section
```yaml
logging:
  log_level: INFO            # DEBUG|INFO|WARNING|ERROR
  tensorboard_dir: ./logs/tensorboard
  wandb_project: self-improving-ai
  wandb_enabled: false       # Set true to enable tracking
```

## Environment Variables

Override config.yaml with environment variables:

```bash
export BATCH_SIZE=8
export LR=0.0001
export MAX_INTERACTIONS=200
export LOG_LEVEL=DEBUG
export DEVICE=cuda
```

## Common Configurations

### Fast Testing (CPU)
```yaml
training:
  batch_size: 2
  num_epochs: 1
  max_interactions_per_cycle: 10

resources:
  device: cpu
  max_ram_usage_gb: 4
```

### Production Training (GPU)
```yaml
training:
  batch_size: 8
  learning_rate: 0.0002
  num_epochs: 3
  max_interactions_per_cycle: 150

resources:
  device: cuda
  max_gpu_memory_gb: 24
  max_ram_usage_gb: 64
```

### Research/Experimentation
```yaml
training:
  batch_size: 16
  learning_rate: 0.0001
  num_epochs: 5
  max_interactions_per_cycle: 300

logging:
  wandb_enabled: true
```

## Validation

Configuration is validated on startup. Check logs for validation errors:
```bash
python train.py 2>&1 | grep -i "config\|error"
```