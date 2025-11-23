# Training Monitoring Guide

## TensorBoard

### Start TensorBoard
```bash
tensorboard --logdir logs/tensorboard --port 6006
# Open http://localhost:6006
```

### Key Metrics
- Training loss (should decrease)
- Validation accuracy (should increase)
- Learning rate schedule
- Gradient norms
- GPU memory usage

## Command Line Monitoring

### Training Progress
```bash
tail -f logs/training_*.log | grep -E "Phase|Loss|Accuracy"
```

### GPU Status
```bash
# Real-time GPU monitoring
watch -n 1 nvidia-smi

# Detailed process monitoring
nvidia-smi dmon -s pucm
```

### System Resources
```bash
# Memory usage
watch -n 1 free -h

# Disk usage
watch -n 1 "df -h | grep -E 'Filesystem|app'"

# CPU usage
top -p $(pidof python)
```

## Weights & Biases Integration

### Enable WandB
```bash
# In config.yaml or .env
WANDB_ENABLED=True
WANDB_PROJECT=self-improving-ai

# Login once
wandb login
```

### View Results
- Dashboard: https://wandb.ai
- Real-time metrics, logs, and artifacts
- Compare experiments across runs

## Alert Thresholds

### Warning Signs
- Loss not decreasing: check learning rate
- Accuracy plateauing: check for overfitting
- GPU memory growing: possible memory leak
- Training speed dropping: CPU bottleneck or thermal throttling

### Success Indicators
- Loss decreasing consistently
- Validation accuracy improving
- GPU utilization 80%+
- Convergence within 150 interactions

## Log File Locations