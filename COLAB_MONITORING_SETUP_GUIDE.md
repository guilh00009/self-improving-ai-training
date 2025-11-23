# Colab Execution Monitoring Framework Setup Guide

## Overview
This guide walks through setting up and using the comprehensive monitoring framework for Google Colab training execution.

## Components

### 1. Google Drive Sync Manager
Handles checkpoint syncing with Google Drive with integrity verification.

**Features:**
- Authenticate with Google Drive
- Upload/download checkpoints with hash verification
- Automatic retry on network failures
- Metrics syncing to Drive

**Setup in Colab:**
```python
from src.modules.monitoring.google_drive_sync_manager import GoogleDriveSyncManager

sync_manager = GoogleDriveSyncManager(colab_mode=True)
sync_manager.authenticate()
sync_manager.mount_drive()

success, msg = sync_manager.upload_checkpoint(
    local_path="/path/to/checkpoint.pt",
    drive_relative_path="training_checkpoints/phase1/checkpoint.pt"
)
```

### 2. Metrics Aggregator
Parses training logs and detects convergence patterns.

**Features:**
- Parse loss trajectories from logs
- Detect convergence automatically
- Detect training divergence
- Generate aggregated phase metrics

**Usage:**
```python
from src.modules.monitoring.metrics_aggregator import MetricsAggregator

aggregator = MetricsAggregator()
metrics = aggregator.parse_training_log("training.log")
aggregated = aggregator.aggregate_phase_metrics(metrics)

converged, rate = aggregator.detect_convergence(metrics["losses"])
aggregator.save_aggregated_metrics(aggregated, "metrics_summary.json")
```

### 3. Error Detection System
Automatically detects training failures and issues.

**Detected Error Types:**
- CUDA out of memory
- NaN/Inf loss values
- Device not found
- Timeouts
- File/import errors
- Configuration errors
- Loss divergence
- Checkpoint errors
- Drive sync errors

**Usage:**
```python
from src.modules.monitoring.error_detector import ErrorDetector

detector = ErrorDetector()
errors = detector.analyze_log_file("training.log")
report = detector.generate_error_report()
detector.save_error_report("error_report.json")

critical_errors = detector.get_critical_errors()
```

### 4. Checkpoint Validator
Verifies checkpoint integrity after download/upload.

**Validation Checks:**
- File exists and non-empty
- Loads without errors
- Contains required keys
- Model weights have no NaN/Inf
- Metadata is valid

**Usage:**
```python
from src.modules.monitoring.checkpoint_validator import CheckpointValidator

validator = CheckpointValidator()
results = validator.full_validation("checkpoint.pt")

if results["all_valid"]:
    print("Checkpoint is valid and ready to use")
else:
    print("Checkpoint validation failed")
    for msg in results["messages"]:
        print(f"  - {msg}")
```

### 5. Alert System
Monitors metrics and raises alerts for critical issues.

**Alert Types:**
- `low_improvement`: Training improvement < 1%
- `divergence`: Loss diverging significantly
- `oom`: Out of memory detected
- `timeout`: Training timeout
- `checkpoint_error`: Checkpoint save/load failed

**Usage:**
```python
from src.modules.monitoring.alert_system import AlertSystem, AlertLevel

alert_system = AlertSystem()

def on_divergence_alert(alert):
    print(f"CRITICAL: {alert['message']}")
    # Send notification, adjust training, etc.

alert_system.register_callback("divergence", on_divergence_alert)
alert_system.check_training_metrics(metrics)
alert_system.save_alert_log("alerts.json")
```

### 6. Phase Transition Validator
Confirms Phase 1 success before Phase 2 launch.

**Phase 1 Success Criteria:**
- Training converged
- Loss improved by ≥5%
- No loss divergence
- Final checkpoint loadable
- Model weights valid (no NaN/Inf)
- ≥50 iterations completed
- Reasonable batch time

**Usage:**
```python
from src.modules.monitoring.phase_transition_validator import PhaseTransitionValidator

validator = PhaseTransitionValidator()
success, details = validator.validate_phase_1_completion(
    metrics=aggregated_metrics,
    checkpoint_valid=True,
    error_report=error_report
)

if success:
    print("✓ Phase 1 complete - ready for Phase 2")
    validator.save_phase_validation(details, "phase1_validation.json")
else:
    print("✗ Phase 1 validation failed")
```

### 7. Execution Dashboard
Generates HTML dashboard for real-time monitoring.

**Dashboard Features:**
- Training metrics visualization
- Convergence status
- Error summary
- Phase status tracking
- Real-time updates

**Usage:**
```python
from src.modules.monitoring.execution_dashboard import ExecutionDashboard

dashboard = ExecutionDashboard("My Training Session")
dashboard.update_metrics(aggregated_metrics)
dashboard.update_errors(error_report)
dashboard.update_phase_status(1, "running", {"iteration": 50})

dashboard.save_html("dashboard.html")
dashboard.save_json_status("status.json")
```

## Integration with Colab Notebook

### Minimal Setup
Add this to your Colab notebook:

```python
# Cell 1: Install and import
!pip install --quiet google-auth-oauthlib google-auth-httplib2 google-api-python-client

import sys
sys.path.insert(0, '/content/drive/MyDrive/self_improving_ai_2153')

from src.modules.monitoring.google_drive_sync_manager import GoogleDriveSyncManager
from src.modules.monitoring.metrics_aggregator import MetricsAggregator
from src.modules.monitoring.error_detector import ErrorDetector
from src.modules.monitoring.checkpoint_validator import CheckpointValidator
from src.modules.monitoring.alert_system import AlertSystem, AlertLevel
from src.modules.monitoring.execution_dashboard import ExecutionDashboard

# Cell 2: Setup monitoring
sync_manager = GoogleDriveSyncManager(colab_mode=True)
sync_manager.authenticate()
sync_manager.mount_drive()

dashboard = ExecutionDashboard("Phase 1 Training")
alert_system = AlertSystem()

# Cell 3: During training, periodically update monitoring
def monitoring_step(iteration, loss):
    dashboard.update_metrics({
        "loss_trajectory": {"final_loss": loss},
        "convergence": {"converged": False}
    })
    alert_system.check_training_metrics(dashboard.metrics)
    
    if iteration % 10 == 0:
        dashboard.save_html("/content/drive/MyDrive/dashboard.html")

# Cell 4: After training
metrics = aggregator.parse_training_log("training.log")
errors = detector.analyze_log_file("training.log")
checkpoint_results = validator.full_validation("checkpoint.pt")

success, validation = validator.validate_phase_1_completion(
    metrics=aggregator.aggregate_phase_metrics(metrics),
    checkpoint_valid=checkpoint_results["all_valid"],
    error_report=errors.generate_error_report()
)
```

## Common Workflows

### Monitor Training Progress
```python
# Every N iterations in training loop:
dashboard.update_metrics({
    "loss_trajectory": loss_trajectory,
    "convergence": convergence_status,
    "divergence_detected": divergence_detected
})
dashboard.update_phase_status(1, "running", {"iteration": current_iteration})
dashboard.save_html("dashboard.html")
```

### Detect and Handle Training Issues
```python
# Check for problems
alert_system.check_training_metrics(aggregated_metrics)
critical_errors = detector.get_critical_errors()

if critical_errors:
    # Implement recovery
    logger.error(f"Critical errors detected: {len(critical_errors)}")
    # Reduce learning rate, restart from checkpoint, etc.
```

### Sync Checkpoints Regularly
```python
# After each phase/epoch
success, msg = sync_manager.upload_checkpoint(
    local_path="checkpoint.pt",
    drive_relative_path=f"checkpoints/phase1/epoch_{epoch}.pt"
)

if success:
    # Download and validate
    sync_manager.download_checkpoint(
        drive_relative_path=f"checkpoints/phase1/epoch_{epoch}.pt",
        local_path="checkpoint_verified.pt"
    )
    results = validator.full_validation("checkpoint_verified.pt")
```

### Validate Phase Completion
```python
# After Phase 1 training
is_complete, validation_report = validator.validate_phase_1_completion(
    metrics=aggregated_metrics,
    checkpoint_valid=checkpoint_results["all_valid"],
    error_report=error_report
)

validator.save_phase_validation(validation_report, "phase1_validation.json")

if is_complete:
    # Proceed to Phase 2
    logger.info("✓ Ready for Phase 2")
else:
    # Show what criteria weren't met
    for check_name, check_result in validation_report["checks"].items():
        if not check_result["passed"]:
            logger.warning(f"✗ {check_name}: {check_result}")
```

## Troubleshooting

### Drive Authentication Fails
- Ensure you've run `!pip install google-auth-oauthlib`
- Run in Colab cell with output enabled
- Accept permission prompt

### Checkpoint Validation Fails
- Check file isn't corrupted: `torch.load(path, map_location='cpu')`
- Verify checkpoint has required keys: `model_state_dict`, `optimizer_state_dict`, `epoch`
- Check for NaN/Inf in weights

### Metrics Not Being Detected
- Verify log file uses expected formats
- Check patterns in error_detector.py match your log format
- Log example lines with loss values

### Dashboard Not Updating
- Ensure metrics dictionary has required keys
- Check HTML output directory is writable
- Verify Phase status dict is properly formatted

## API Reference

See individual module docstrings for complete API:
- `google_drive_sync_manager.py`: GoogleDriveSyncManager class
- `metrics_aggregator.py`: MetricsAggregator class
- `error_detector.py`: ErrorDetector class
- `checkpoint_validator.py`: CheckpointValidator class
- `alert_system.py`: AlertSystem class
- `phase_transition_validator.py`: PhaseTransitionValidator class
- `execution_dashboard.py`: ExecutionDashboard class

## Next Steps
1. Set up Google Drive authentication
2. Mount Drive in Colab
3. Create dashboard instance
4. Register alert callbacks
5. Periodically call dashboard updates during training
6. After training, validate Phase 1 completion