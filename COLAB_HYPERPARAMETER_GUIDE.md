# Hyperparameter Tuning Guide for Colab T4 Training

## Overview

This guide helps adjust hyperparameters based on your GPU, memory, and performance goals.

## Critical Hyperparameters for T4 (16GB VRAM)

### 1. Batch Size (`batch_size`)

**Default:** 4

**Effect:** Directly impacts GPU memory and training stability

**Memory Usage Estimate:**
| batch_size | GPU Memory | Notes |
|------------|-----------|-------|
| 1 | 11-12 GB | Very slow convergence |
| 2 | 12-13 GB | Conservative, reliable |
| 4 | 13-14 GB | **DEFAULT - Recommended** |
| 8 | ~15 GB | May cause OOM on T4 |

**How to Adjust:**
```yaml
colab_t4:
  batch_size: 2  # Increase if GPU has <50% usage
                 # Decrease if OOM errors occur
```

**Decision Tree:**
- ✅ If GPU memory <85%: Can increase batch_size
- ✅ If 85-90%: Keep current batch_size
- ❌ If >90%: Reduce batch_size immediately
- ❌ If OOM: Reduce by 50% and check again

---

### 2. Gradient Accumulation (`gradient_accumulation_steps`)

**Default:** 4

**Purpose:** Simulate larger batch size (4 batch_size × 4 accumulation = 16 effective batch)

**How It Works:**
- Train 4 samples
- Accumulate gradients without updating weights
- Repeat 4 times
- Update weights once (like batch_size=16)
- **No extra GPU memory needed!**

**Formula:**