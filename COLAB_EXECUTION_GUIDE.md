# Google Colab Execution Guide - Samful 4B LoRA Training

## Overview
This guide provides step-by-step instructions to execute the self-improving AI training pipeline on Google Colab with T4 GPU. Expected runtime: 2-4 hours for 150 training interactions.

## Prerequisites Checklist

Before starting, verify:
- [ ] HuggingFace account created (free at huggingface.co)
- [ ] HuggingFace API token generated (Settings → Access Tokens)
- [ ] Google Drive account with 5GB+ free space
- [ ] Colab Pro (optional, for longer runtime without interruption)
- [ ] Internet connection stable for 2-4 hours

## Part 1: Initial Setup (5 minutes)

### Step 1.1: Open Colab Notebook
1. Go to https://colab.research.google.com
2. Click "File" → "New notebook"
3. Rename to "Samful-4B-Training"

### Step 1.2: Check GPU Availability
Copy and run this cell:
```python
import torch
print(f"GPU Available: {torch.cuda.is_available()}")
print(f"GPU Name: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'N/A'}")
print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB" if torch.cuda.is_available() else "N/A")
```
Expected output: Should show T4 GPU with 16GB VRAM

### Step 1.3: Install Dependencies
```bash
pip install --no-input -q torch torchvision torchaudio
pip install --no-input -q transformers peft pydantic pyyaml requests beautifulsoup4 pillow
pip install --no-input -q wandb tensorboard
pip install --no-input -q google-colab google-auth-oauthlib google-auth-httplib2
```

### Step 1.4: Mount Google Drive
```python
from google.colab import drive
drive.mount('/content/drive', force_remount=True)
print("Google Drive mounted successfully")
```

### Step 1.5: Clone Project Repository
```bash
cd /content/drive/MyDrive
if [ ! -d "self_improving_ai" ]; then
  git clone https://github.com/yourusername/self_improving_ai self_improving_ai
fi
cd self_improving_ai
pwd
```
Expected: Should show `/content/drive/MyDrive/self_improving_ai`

## Part 2: Configuration & Validation (10 minutes)

### Step 2.1: Load Configuration
```python
import yaml
import json
from pathlib import Path

config_path = Path('/content/drive/MyDrive/self_improving_ai/config/training_config_colab_t4.yaml')
with open(config_path) as f:
    config = yaml.safe_load(f)

print("Training Configuration:")
print(f"  Batch Size: {config.get('batch_size')}")
print(f"  Gradient Accumulation: {config.get('gradient_accumulation_steps')}")
print(f"  Learning Rate: {config.get('learning_rate')}")
print(f"  Max Interactions: {config.get('max_interactions')}")
print(f"  FP16 Enabled: {config.get('use_fp16', True)}")
print(f"  Convergence Patience: {config.get('convergence_patience')}")
```

### Step 2.2: Set HuggingFace Token
```python
from huggingface_hub import login
import getpass

hf_token = getpass.getpass("Enter your HuggingFace token: ")
login(token=hf_token)
print("✓ HuggingFace authentication successful")
```

### Step 2.3: Validate Pipeline
```bash
cd /content/drive/MyDrive/self_improving_ai
python -c "
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

print('Validating pipeline components...')
try:
    from src.modules.model_management.lora_trainer import LoraTrainer
    from src.modules.data_acquisition.ui_dataset_generator import UIDatasetGenerator
    print('✓ All modules imported successfully')
except Exception as e:
    print(f'✗ Module import failed: {e}')
    sys.exit(1)
"
```

## Part 3: Dataset Preparation (15 minutes)

### Step 3.1: Generate Synthetic UI Dataset
```python
import sys
from pathlib import Path

sys.path.insert(0, '/content/drive/MyDrive/self_improving_ai')
from src.modules.data_acquisition.ui_dataset_generator import UIDatasetGenerator

print("Generating synthetic UI dataset...")
dataset_gen = UIDatasetGenerator(num_examples=180, seed=42)
synthetic_data = dataset_gen.generate()

print(f"✓ Generated {len(synthetic_data)} UI interaction examples")
print(f"Sample data keys: {list(synthetic_data[0].keys())}")
```

### Step 3.2: Create Dataset Splits
```python
import json
from sklearn.model_selection import train_test_split

train_data, temp_data = train_test_split(synthetic_data, test_size=0.3, random_state=42)
val_data, test_data = train_test_split(temp_data, test_size=0.5, random_state=42)

data_dir = Path('/content/drive/MyDrive/self_improving_ai/data/colab_run')
data_dir.mkdir(parents=True, exist_ok=True)

with open(data_dir / 'train.json', 'w') as f:
    json.dump(train_data, f, indent=2)
with open(data_dir / 'val.json', 'w') as f:
    json.dump(val_data, f, indent=2)
with open(data_dir / 'test.json', 'w') as f:
    json.dump(test_data, f, indent=2)

print(f"✓ Dataset splits created:")
print(f"  Train: {len(train_data)} examples")
print(f"  Val: {len(val_data)} examples")
print(f"  Test: {len(test_data)} examples")
```

## Part 4: Model Training (2-3 hours)

### Step 4.1: Initialize Trainer
```python
import torch
from src.modules.model_management.lora_trainer import LoraTrainer

print("Initializing LoRA trainer...")
trainer = LoraTrainer(
    model_id="Guilherme34/Samful",
    output_dir="/content/drive/MyDrive/self_improving_ai/checkpoints/colab_run",
    config=config
)
print("✓ Trainer initialized")
print(f"  Model params: {trainer.model.num_parameters() if hasattr(trainer.model, 'num_parameters') else 'unknown'}")
```

### Step 4.2: Setup Monitoring
```python
import wandb

wandb.init(
    project="samful-training",
    config=config,
    tags=["colab", "t4-gpu", "lora"]
)
print("✓ Weights & Biases monitoring initialized")
```

### Step 4.3: Run Training Loop
```python
import logging
logging.basicConfig(level=logging.INFO)

print("Starting training...")
print(f"{'Iteration':<10} {'Loss':<12} {'GPU Mem':<12} {'Speed':<15} {'Patience':<10}")
print("-" * 65)

try:
    history = trainer.train(
        train_data=train_data,
        val_data=val_data,
        config=config
    )
    print("\n✓ Training completed successfully")
except KeyboardInterrupt:
    print("\n⚠ Training interrupted by user")
    trainer.save_checkpoint("interrupted")
except Exception as e:
    print(f"\n✗ Training failed: {e}")
    trainer.save_checkpoint("failed")
    raise
```

### Step 4.4: Monitor Training Progress
During training, watch for:
- **Loss trend**: Should decrease 10-15% every 20 iterations
- **GPU memory**: Should stay below 14GB (yellow warning at 13GB)
- **Validation loss**: Should improve every 50 iterations
- **Iterations/second**: Should be 4-6 on T4

If you see:
- Memory spike above 14GB → reduce batch_size in config
- Loss stagnant for 30+ iterations → check learning rate
- Training speed < 2 iter/sec → check data loading

## Part 5: Evaluation & Save (30 minutes)

### Step 5.1: Evaluate on Test Set
```python
print("Running evaluation on test set...")
test_results = trainer.evaluate(test_data)

print("\nTest Results:")
print(f"  Loss: {test_results.get('loss', 'N/A'):.4f}")
print(f"  Perplexity: {test_results.get('perplexity', 'N/A'):.2f}")
print(f"  Accuracy: {test_results.get('accuracy', 'N/A'):.2%}")
```

### Step 5.2: Save Final Model
```python
checkpoint_path = trainer.save_checkpoint("final")
print(f"✓ Model saved to: {checkpoint_path}")

metadata = {
    "model_id": "Guilherme34/Samful",
    "training_interactions": config.get('max_interactions'),
    "final_loss": history[-1]['loss'] if history else None,
    "convergence_iteration": len(history),
    "timestamp": str(datetime.now()),
    "gpu_type": "T4",
    "colab_runtime": "standard"
}

with open(f"{checkpoint_path}/metadata.json", 'w') as f:
    json.dump(metadata, f, indent=2)
print("✓ Metadata saved")
```

### Step 5.3: Download Results
```python
import shutil
from datetime import datetime

results_dir = Path('/content/drive/MyDrive/self_improving_ai/results')
results_dir.mkdir(exist_ok=True)

timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
run_dir = results_dir / f"run_{timestamp}"
run_dir.mkdir(exist_ok=True)

shutil.copy(checkpoint_path / "adapter_config.json", run_dir)
shutil.copy(checkpoint_path / "adapter_model.bin", run_dir)
shutil.copy(f"{checkpoint_path}/metadata.json", run_dir)

print(f"✓ Results saved to: {run_dir}")
print(f"  Download these files to your local machine after training completes")
```

## Troubleshooting

### GPU Out of Memory (OOM)
**Error**: `RuntimeError: CUDA out of memory`
**Solution**:
1. Reduce batch_size from 4 to 2 in config
2. Increase gradient_accumulation from 4 to 8
3. Restart runtime: Runtime → Restart runtime

### Model Loading Fails
**Error**: `Model not found` or `403 Unauthorized`
**Solution**:
1. Verify HuggingFace token is correct
2. Check model ID: `Guilherme34/Samful`
3. Try: `huggingface-cli login`

### Session Timeout
**Error**: `Notebook disconnected`
**Solution**:
1. Use Colab Pro for longer sessions
2. Add checkpoint save every 50 iterations
3. Resume from last checkpoint if interrupted

### Slow Training
**If < 2 iterations/sec**:
1. Check GPU utilization: `nvidia-smi`
2. Reduce num_workers in DataLoader to 2
3. Set pin_memory=True for data loading

## Expected Timeline

| Phase | Duration | Status |
|-------|----------|--------|
| Setup & Validation | 15 min | Quick |
| Dataset Preparation | 15 min | Quick |
| Training (150 interactions) | 120-180 min | Main |
| Evaluation | 15 min | Quick |
| **Total** | **165-225 min** | **2.75-3.75 hours** |

## Success Criteria

✓ Training completes without OOM errors
✓ Loss decreases from start to end
✓ Validation loss improves every 50-100 iterations
✓ Final checkpoint saves successfully
✓ Model remains loadable for inference
✓ All results downloadable from Drive

## Next Steps

After training completes:
1. Download checkpoint from Google Drive
2. Load locally: `trainer.load_checkpoint("final")`
3. Test inference with sample UI tasks
4. Compare with baseline model performance