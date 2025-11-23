# Google Colab Samful 4B Training Setup Guide

## Quick Start (5 minutes)

### Step 1: Open Colab Notebook
1. Download `colab_samful_4b_training.ipynb` to your computer
2. Go to [Google Colab](https://colab.research.google.com/)
3. Click "File" → "Upload notebook" → Select the downloaded file

### Step 2: Configure GPU
1. Click "Runtime" → "Change runtime type"
2. Select "GPU" under "Hardware accelerator"
3. Confirm you have T4 GPU selected (or L4 for faster training)
4. Click "Save"

### Step 3: Run Notebook
1. Execute cells in order (Shift+Enter to run each cell)
2. When prompted, authorize Google Drive access
3. Monitor GPU memory in the output logs
4. Training will automatically save checkpoints to Google Drive

## Expected Timeline

| Phase | Duration | Iterations | GPU Memory |
|-------|----------|-----------|------------|
| Setup & Model Loading | 2-3 min | - | ~8-10 GB |
| Data Preparation | 1-2 min | - | ~10 GB |
| Training (3 epochs) | 90-180 min | 150 (or less with early stop) | ~13-14 GB |
| **Total** | **2-4 hours** | - | - |

## Memory Requirements

**Google Colab T4 GPU:**
- VRAM: 16GB (sufficient)
- Recommended Google Drive Space: 15GB
- System RAM: Auto-managed by Colab

**Configuration used:**
- Batch size: 4
- Gradient accumulation: 4 (effective batch = 16)
- Mixed precision: FP16
- Peak GPU memory: ~13-14GB (85-90% of T4 capacity)

## Checkpoints Saved

Checkpoints are automatically saved to Google Drive at: