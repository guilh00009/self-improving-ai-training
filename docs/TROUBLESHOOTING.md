# Troubleshooting Guide

## Common Issues

### GPU Issues

#### "CUDA out of memory"
**Solution:**
1. Reduce batch_size in config.yaml (try 2 or 4)
2. Enable gradient accumulation
3. Use mixed precision training (default enabled)
4. Check other processes: `nvidia-smi`

#### "GPU not detected"
**Solution:**
```bash
nvidia-smi  # Verify GPU driver
python -c "import torch; print(torch.cuda.is_available())"
pip install torch --force-reinstall
```

#### Slow training with GPU
**Solution:**
- Monitor GPU: `nvidia-smi dmon -s pucm`
- Check GPU utilization (should be 80%+)
- Increase batch_size if VRAM available
- Reduce num_workers in DataLoader

### Installation Issues

#### "No module named 'transformers'"
**Solution:**
```bash
pip install transformers --upgrade
pip check  # Verify dependencies
```

#### "CUDA compatibility error"
**Solution:**
```bash
# Check versions match
python -c "import torch; print(f'PyTorch {torch.__version__}, CUDA {torch.version.cuda}')"

# Reinstall compatible versions
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### Configuration Issues

#### "Config key not found"
**Solution:**
1. Check config.yaml syntax (use YAML validator)
2. Verify key spelling (dot notation for nested keys)
3. Check defaults in ConfigManager if key optional

#### "Resource validation failed"
**Solution:**
```bash
python validate_environment.py  # Get detailed report
```

### Data Issues

#### "Synthetic dataset not found"
**Solution:**
```bash
python -c "from src.modules.data_acquisition.ui_dataset_generator import SyntheticUIDataset; SyntheticUIDataset().generate_dataset()"
```

#### "Web scraper blocked"
**Solution:**
1. Check domain in whitelist
2. Verify robots.txt allows scraping
3. Increase request_delay in SafeScraperAPI
4. Check internet connection

## Debug Mode

### Enable verbose logging
```bash
export LOG_LEVEL=DEBUG
python train.py
```

### Monitor all metrics
```bash
tensorboard --logdir logs/tensorboard --port 6006
# Open http://localhost:6006
```

### Check system resources
```bash
# Memory
free -h
ps aux | sort -k3 -nr | head -5

# GPU
nvidia-smi -l 1

# Disk
df -h
```

## Performance Debugging

### Training too slow
1. Check GPU utilization: `nvidia-smi dmon`
2. Profile training: add `%timeit` in code
3. Check data loading: `pytorch_lightning --profile_memory`
4. Reduce checkpoint frequency

### High memory usage
1. Monitor with `nvidia-smi`
2. Reduce batch_size
3. Enable gradient checkpointing (research feature)
4. Decrease num_workers in DataLoader

### Model convergence issues
1. Check loss curves in TensorBoard
2. Verify learning rate (default 2e-4)
3. Try different optimizers (AdamW, SGD)
4. Check training data quality

## Getting Help

1. **Check logs:**
   ```bash
   tail -f logs/*.log
   ```

2. **Validate setup:**
   ```bash
   python validate_environment.py
   ```

3. **Test individual modules:**
   ```bash
   python -c "from src.config import ConfigManager; print(ConfigManager().config)"
   ```

4. **Check dependencies:**
   ```bash
   pip list | grep -E "torch|transformers|playwright"
   ```