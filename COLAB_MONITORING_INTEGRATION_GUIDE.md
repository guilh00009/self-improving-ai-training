# Colab Monitoring Framework Integration Guide

## Overview

This guide provides step-by-step instructions to integrate the 7-module monitoring framework into your Colab training environment. The monitoring system provides:

- **Real-time metrics aggregation** (loss, validation scores, convergence tracking)
- **Automated error detection** (OOM, NaN, divergence, timeouts)
- **Google Drive checkpoint synchronization** (automatic backup and recovery)
- **Phase transition validation** (success criteria verification)
- **Alert system** (critical event notifications)
- **Execution dashboard** (training visualization and reporting)
- **Checkpoint validation** (integrity verification and recovery)

## Prerequisites

### API Credentials
1. **Google Drive OAuth Token** (for checkpoint sync)
   - Required only if using Google Drive checkpoint backup
   - Optional: Can be skipped for local monitoring only
   - Setup: Use `!gcloud auth application-default login` in Colab first cell

### Model Files
- Base models must exist at: `/app/self_improving_ai_2153/checkpoints/`
- Required checkpoints: `samful_4b_base`, `nanochat_base`
- Verify: `!ls -la /app/self_improving_ai_2153/checkpoints/`

### Synthetic Dataset
- Dataset location: `/app/self_improving_ai_2153/data/synthetic_ui_dataset/`
- Minimum size: 1000 examples
- Verify: `!python -c "import os; print(len(os.listdir('/app/self_improving_ai_2153/data/synthetic_ui_dataset/')))"`

### Environment Setup
- Runtime: T4 GPU or higher (16GB VRAM minimum)
- Python 3.8+
- Required packages: transformers, torch, peft, jinja2, pydantic

## Step-by-Step Setup

### Step 1: Authenticate Google Drive (Optional but Recommended)

Add this cell at the beginning of your notebook:

```python
# Authenticate Google Drive for checkpoint synchronization
!gcloud auth application-default login
from google.colab import drive
drive.mount('/content/drive')
print("✓ Google Drive mounted successfully")
```

**Notes:**
- This step is optional if you only want local monitoring
- If you skip this, comment out Drive sync calls in later cells
- Authentication is one-time per session

### Step 2: Import Monitoring Modules

Add this cell after GPU detection:

```python
import sys
sys.path.insert(0, '/app/self_improving_ai_2153')

from src.modules.monitoring.google_drive_sync_manager import GoogleDriveSyncManager
from src.modules.monitoring.metrics_aggregator import MetricsAggregator
from src.modules.monitoring.error_detector import ErrorDetector
from src.modules.monitoring.checkpoint_validator import CheckpointValidator
from src.modules.monitoring.alert_system import AlertSystem
from src.modules.monitoring.phase_transition_validator import PhaseTransitionValidator
from src.modules.monitoring.execution_dashboard import ExecutionDashboard

print("✓ All monitoring modules imported successfully")
```

### Step 3: Initialize Monitoring Components

Add this cell before training loop:

```python
import torch

drive_manager = GoogleDriveSyncManager(
    drive_mount_path='/content/drive',
    project_dir='/app/self_improving_ai_2153'
)

metrics_agg = MetricsAggregator()

error_detector = ErrorDetector()

checkpoint_validator = CheckpointValidator(
    checkpoint_dir='/app/self_improving_ai_2153/checkpoints'
)

alert_system = AlertSystem()

phase_validator = PhaseTransitionValidator()

dashboard = ExecutionDashboard()

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"✓ Device: {device}")
print(f"✓ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
print("✓ All monitoring components initialized")
```

### Step 4: Integrate with Training Loop

Add monitoring calls inside your training loop:

```python
import time

for epoch in range(num_epochs):
    for batch_idx, (inputs, labels) in enumerate(train_loader):
        iteration = epoch * len(train_loader) + batch_idx
        
        inputs, labels = inputs.to(device), labels.to(device)
        
        # Forward pass
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        
        # Log iteration metrics
        gpu_memory = torch.cuda.memory_allocated() / 1e9
        metrics_agg.log_iteration(
            iteration=iteration,
            loss=loss.item(),
            learning_rate=optimizer.param_groups[0]['lr'],
            gpu_memory_gb=gpu_memory
        )
        
        # Check for errors in loss values
        error_detected = error_detector.check_patterns(f"Loss: {loss.item()}")
        if error_detected:
            alert_system.trigger_alert(f"Error detected at iteration {iteration}: {error_detected}")
            print(f"⚠ Alert: {error_detected}")
        
        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        # Periodic checkpoint sync (every 100 iterations)
        if (iteration + 1) % 100 == 0:
            checkpoint_path = f'/app/self_improving_ai_2153/checkpoints/training_ckpt_{iteration}.pt'
            torch.save({
                'iteration': iteration,
                'model_state_dict': model.state_dict(),
                'loss': loss.item(),
                'gpu_memory': gpu_memory
            }, checkpoint_path)
            
            # Validate checkpoint
            is_valid = checkpoint_validator.validate(checkpoint_path)
            
            # Sync to Drive
            drive_manager.sync_checkpoint(checkpoint_path)
            
            print(f"✓ Checkpoint saved and synced (iteration {iteration})")
        
        if (batch_idx + 1) % 50 == 0:
            print(f"Epoch {epoch}, Batch {batch_idx + 1}, Loss: {loss.item():.4f}, GPU: {gpu_memory:.2f}GB")
```

### Step 5: Post-Training Monitoring Summary

Add this cell after training completes:

```python
# Generate metrics summary
summary = metrics_agg.generate_summary()
print("\n" + "=" * 60)
print("TRAINING SUMMARY")
print("=" * 60)
print(f"Total iterations: {summary.get('total_iterations', 0)}")
print(f"Final loss: {summary.get('final_loss', 'N/A'):.4f}")
print(f"Best loss: {summary.get('best_loss', 'N/A'):.4f}")
print(f"Convergence iteration: {summary.get('convergence_iteration', 'Not converged')}")

# Validate final checkpoint
final_ckpt = f'/app/self_improving_ai_2153/checkpoints/final_model.pt'
torch.save({
    'model_state_dict': model.state_dict(),
    'final_loss': summary.get('final_loss'),
    'total_iterations': summary.get('total_iterations')
}, final_ckpt)

is_valid = checkpoint_validator.validate_final_checkpoint(final_ckpt)
print(f"\nFinal checkpoint validation: {'PASS' if is_valid else 'FAIL'}")

# Check Phase 1 completion criteria
phase_complete = phase_validator.validate_phase_1_completion(
    total_iterations=summary.get('total_iterations', 0),
    final_loss=summary.get('final_loss', float('inf')),
    best_loss=summary.get('best_loss', float('inf')),
    convergence_detected=summary.get('convergence_iteration') is not None
)

print(f"Phase 1 completion: {'SUCCESS' if phase_complete else 'INCOMPLETE'}")

# Generate HTML dashboard
html_report = dashboard.generate_html_report(
    metrics=summary,
    training_curves={'loss': metrics_agg.loss_history if hasattr(metrics_agg, 'loss_history') else []}
)

report_path = '/app/self_improving_ai_2153/training_dashboard.html'
with open(report_path, 'w') as f:
    f.write(html_report)
print(f"\n✓ Dashboard report saved to: {report_path}")

# Sync final metrics
drive_manager.sync_metrics(summary)
print("✓ Final metrics synced to Google Drive")
```

## Real-Time Monitoring Interpretation

### Loss Values
- **Healthy**: Decreasing loss, smooth curve
- **Warning**: Loss increases suddenly, NaN/Inf values
- **Action**: Check learning rate, reduce batch size, verify data quality

### GPU Memory
- **Healthy**: 70-85% utilization
- **Warning**: Above 90% or below 30%
- **Action**: Adjust batch size, enable gradient checkpointing

### Convergence Indicator
- **Phase 1 Success**: Loss improvement &gt;5%, plateau &lt;0.1% per 15 iterations
- **Phase 1 Failure**: Loss increases, constant values, NaN
- **Action**: Restart training, check hyperparameters

## Troubleshooting

### Google Drive Sync Fails
**Error**: "Permission denied" or "authentication required"
**Solution**:
1. Run `!gcloud auth application-default login` in first cell
2. Follow browser authentication flow
3. Re-mount Drive: `from google.colab import drive; drive.mount('/content/drive')`

### Metrics Not Logging
**Error**: "MetricsAggregator returned None"
**Solution**:
1. Check metrics_agg is initialized before training
2. Verify metrics_agg.log_iteration() called each iteration
3. Check no exceptions in log_iteration() call

### Checkpoint Validation Fails
**Error**: "Checkpoint file corrupted"
**Solution**:
1. Verify checkpoint path is valid
2. Check disk space available
3. Ensure torch.save() completes before validation call

### Phase Transition Validator Returns False
**Error**: "Phase 1 not complete"
**Reasons**:
- Total iterations &lt; 50
- Final loss &gt; initial loss (divergence)
- No convergence detected within iteration limit
**Solution**: Review Phase 1 success criteria, adjust hyperparameters, restart

## Next Steps After Training

1. **Review Metrics**: Open `training_dashboard.html` to visualize learning curves
2. **Check Phase Status**: Look for "Phase 1 completion: SUCCESS" in output
3. **Save Model**: Download final checkpoint from Google Drive or local storage
4. **Plan Phase 2**: If Phase 1 passed, prepare browser learning tasks
5. **Iterate**: Adjust hyperparameters and restart if Phase 1 failed

## Configuration Parameters (Advanced)

Edit these in monitoring initialization cells to customize behavior:

```python
GoogleDriveSyncManager(
    drive_mount_path='/content/drive',
    sync_frequency_iterations=100,  # Sync every N iterations
    auto_backup=True  # Auto-backup old checkpoints
)

MetricsAggregator(
    convergence_threshold=0.001,  # Loss improvement threshold
    convergence_window=15  # Iterations window for convergence
)

ErrorDetector(
    nan_threshold=0.01,  # % NaN tolerance
    divergence_multiplier=2.0  # Divergence = loss > baseline * multiplier
)
```

## Support

For detailed information about each monitoring module:
- See `/app/self_improving_ai_2153/src/modules/monitoring/` for source code
- Reference `test_monitoring_framework.py` for usage examples
- Check `INTEGRATION_TEST_REPORT.md` for validation results