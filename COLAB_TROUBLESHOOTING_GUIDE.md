# Google Colab T4 Training - Comprehensive Troubleshooting Guide

## Quick Reference

| Issue | Symptom | Solution |
|-------|---------|----------|
| GPU Out of Memory | `CUDA out of memory` | Auto-fallback enabled (batch 4→2) |
| GPU Not Found | `CUDA Available: False` | Runtime → Change runtime type → GPU |
| Drive Mount Fails | `PermissionError` | Click auth link, authorize Colab |
| Slow Training | 5+ min/iteration | Reduce num_workers to 2 |
| Checkpoint Save | `No space left` | Free 10GB+ on Drive, reduce save_total_limit |
| Session Timeout | "Session crashed" | Resume from checkpoint, use Colab Pro for longer sessions |
| Model Load Fails | `Model not found` | Verify model name, check internet, use alternative |

## Issue 1: CUDA Out of Memory (OOM)

**Symptom:** `RuntimeError: CUDA out of memory. Tried to allocate X.XXGiB`

**Root Cause:** Batch size or sequence length too large for 16GB T4 VRAM

**Solutions (in order):**

1. **Automatic Recovery (Built-in)**
   - Notebook automatically reduces batch_size: 4 → 2
   - Increases gradient_accumulation_steps: 4 → 8
   - Maintains effective batch size = 16
   - Training continues seamlessly

2. **Manual Batch Size Reduction**
   ```yaml
   colab_t4:
     batch_size: 2          # Down from 4
     gradient_accumulation_steps: 8  # Up from 4
   ```

3. **Reduce Sequence Length**
   ```yaml
   data:
     max_seq_length: 256    # Down from 512 (~50% memory savings)
   ```

4. **Disable Mixed Precision (Last Resort)**
   ```yaml
   environment:
     mixed_precision: false
   ```
   Note: Much slower but uses less memory

**Prevention:**
- Monitor GPU: `nvidia-smi` during training
- Keep GPU usage <90% (ideally 85%)
- Check memory_monitor output every 50 iterations

---

## Issue 2: GPU Not Detected

**Symptom:** `CUDA Available: False` or no GPU in hardware acceleration

**Solution:**
1. Runtime → Change runtime type
2. Hardware accelerator → Select GPU (T4 recommended)
3. Click Save
4. Runtime → Restart runtime

**Verification:**
```python
import torch
print(torch.cuda.is_available())  # Should be True
print(torch.cuda.get_device_name(0))  # Should show NVIDIA T4
```

---

## Issue 3: Google Drive Mount Authorization

**Symptom:** `PermissionError` or blank authorization popup

**Solution:**
1. Run the mount cell
2. Click the authorization link in output
3. Select your Google account
4. Click "Allow" to grant Colab access
5. Copy verification code
6. Paste code in input box

**Recovery:**
```python
from google.colab import drive
drive.flush_and_unmount()
drive.mount('/content/drive')
```

---

## Issue 4: Slow Training

**Symptom:** Training takes 5+ minutes per iteration (slow: 10+ min, acceptable: 2-4 min)

**Solutions:**

1. **Reduce Data Loading Workers**
   ```yaml
   colab_t4:
     num_workers: 0  # Disable parallel loading if causing hangs
   ```

2. **Check GPU Utilization**
   ```python
   import subprocess
   subprocess.run(['nvidia-smi'])
   ```
   Look for: `GPU-Util: 70%+` (if <50%, data loading is bottleneck)

3. **Clear GPU Cache**
   ```python
   torch.cuda.empty_cache()
   ```

4. **Reduce num_workers Further**
   If training very slow with num_workers=2:
   ```yaml
   colab_t4:
     num_workers: 0
   ```

**Expected Speed:**
- T4: 2-4 iterations/min (30-120 sec per iteration)
- L4: 4-6 iterations/min (10-30 sec per iteration)

---

## Issue 5: Checkpoint Save Fails

**Symptom:** `No space left on device` or permission denied during save

**Solutions:**

1. **Check Drive Space**
   ```python
   import subprocess
   result = subprocess.run(['df', '-h', '/content/drive'], capture_output=True, text=True)
   print(result.stdout)
   ```
   Need: 10GB+ free space

2. **Delete Old Checkpoints**
   - Go to `/MyDrive/samful_checkpoints/`
   - Keep only latest 2 checkpoints
   - Each checkpoint: ~500-800 MB

3. **Increase Save Interval**
   ```yaml
   checkpoint:
     save_steps: 1000    # Save less frequently (vs 500)
     save_total_limit: 2  # Keep fewer checkpoints
   ```

4. **Manual Backup**
   ```python
   peft_model.save_pretrained('/content/drive/MyDrive/backup_model')
   ```

---

## Issue 6: Session Timeout

**Symptom:** "Your session has timed out" or "Session crashed"

**Root Cause:** 
- Free tier: 30 min idle OR 12 hours max duration
- Pro tier: Longer limits (24 hours)

**Solution 1: Resume from Checkpoint**
```python
from peft import PeftModel

model = AutoModelForCausalLM.from_pretrained("Guilherme34/Samful")
peft_model = PeftModel.from_pretrained(
    model,
    '/content/drive/MyDrive/samful_checkpoints/final_model'
)
trainer.train(resume_from_checkpoint=True)
```

**Solution 2: Upgrade to Colab Pro**
- Cost: $10/month
- Benefit: 500 GPU hours/month, 24-hour sessions

**Prevention:**
- Save checkpoints frequently (every 500 steps)
- Colab shows warning ~5 minutes before timeout

---

## Issue 7: Model Loading Fails

**Symptom:** `OSError: Can't load model` or `ConnectionError`

**Solutions:**

1. **Verify Model Name**
   ```python
   model_name = 'Guilherme34/Samful'
   # Visit https://huggingface.co/Guilherme34/Samful to confirm
   ```

2. **Use Alternative Model**
   ```python
   # Similar 4B models:
   model_name = 'Qwen/Qwen2-4B'
   # or
   model_name = 'stabilityai/stablelm-zephyr-3b'
   ```

3. **Accept Model License**
   - Go to https://huggingface.co/Guilherme34/Samful
   - Click "Access the model"
   - Accept license terms

4. **Check Internet Connection**
   ```python
   import socket
   try:
       socket.create_connection(("huggingface.co", 443), timeout=3)
       print("Connection OK")
   except:
       print("No internet connection")
   ```

---

## Issue 8: Tokenizer Problems

**Symptom:** `ValueError: Model not found in tokenizer config`

**Solution:**
```python
tokenizer = AutoTokenizer.from_pretrained(model_name)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token
print(f"Pad token set to: {tokenizer.pad_token}")
```

---

## Performance Benchmarks

| GPU | Batch | Iter/min | Time/150 | Memory |
|-----|-------|----------|----------|--------|
| T4 | 4 | 2-4 | 37-75 min | 13-14 GB |
| L4 | 8 | 4-6 | 25-37 min | 14-15 GB |
| A100 | 32 | 10-15 | 10-15 min | 20-24 GB |

---

## Emergency Diagnostic

```python
import torch
import sys

print("DIAGNOSTIC REPORT")
print("="*60)
print(f"Python: {sys.version}")
print(f"PyTorch: {torch.__version__}")
print(f"CUDA: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"Device: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
print(f"Drive: {os.path.exists('/content/drive')}")
```

---

For detailed solutions, see notebook cell comments or contact support with:
- Full error message
- GPU model and VRAM
- Colab tier (free/Pro)
- Diagnostic report output