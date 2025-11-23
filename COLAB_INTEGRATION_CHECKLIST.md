# Colab Monitoring Framework Integration Checklist

## Pre-Training Setup

- [ ] **Step 1: Verify Project Structure**
  - [ ] `/app/self_improving_ai_2153/src/modules/monitoring/` directory exists with all modules
  - [ ] All 7 Python modules present (google_drive_sync_manager.py, metrics_aggregator.py, etc.)
  - [ ] `__init__.py` in monitoring directory

- [ ] **Step 2: Install Dependencies in Colab**
  ```python
  !pip install --quiet google-auth-oauthlib google-auth-httplib2 google-api-python-client torch
  ```

- [ ] **Step 3: Mount Google Drive**
  ```python
  from google.colab import drive
  drive.mount('/content/drive')
  ```

- [ ] **Step 4: Copy Project to Drive** (if not already there)
  ```bash
  !cp -r /app/self_improving_ai_2153 '/content/drive/MyDrive/'
  ```

- [ ] **Step 5: Import Monitoring Modules**
  ```python
  import sys
  sys.path.insert(0, '/content/drive/MyDrive/self_improving_ai_2153')
  from src.modules.monitoring import *
  ```

## During Training

- [ ] **Training Loop Integration**
  - [ ] Update dashboard every N iterations: `dashboard.update_metrics(...)`
  - [ ] Check for alerts after each metric: `alert_system.check_training_metrics(...)`
  - [ ] Log to file with consistent format for error detection

- [ ] **Checkpoint Saving**
  - [ ] Save checkpoint locally: `torch.save(checkpoint, 'checkpoint.pt')`
  - [ ] Sync to Drive immediately: `sync_manager.upload_checkpoint(...)`
  - [ ] Verify integrity: `validator.full_validation(...)`

- [ ] **Real-Time Monitoring**
  - [ ] Open `/content/drive/MyDrive/dashboard.html` in browser
  - [ ] Check alerts log: `/content/drive/MyDrive/alerts.json`
  - [ ] Monitor error detection: `/content/drive/MyDrive/error_report.json`

## Post-Training Validation

- [ ] **Parse Training Metrics**
  ```python
  metrics = aggregator.parse_training_log('training.log')
  aggregated = aggregator.aggregate_phase_metrics(metrics)
  ```

- [ ] **Analyze Errors**
  ```python
  errors = detector.analyze_log_file('training.log')
  error_report = detector.generate_error_report()
  ```

- [ ] **Validate Checkpoint**
  ```python
  checkpoint_results = validator.full_validation('checkpoint.pt')
  if not checkpoint_results['all_valid']:
      print("Checkpoint validation failed")
  ```

- [ ] **Validate Phase 1 Completion**
  ```python
  success, validation = phase_validator.validate_phase_1_completion(
      metrics=aggregated,
      checkpoint_valid=checkpoint_results['all_valid'],
      error_report=error_report
  )
  ```

- [ ] **Generate Final Report**
  - [ ] Save metrics: `aggregator.save_aggregated_metrics(...)`
  - [ ] Save error report: `detector.save_error_report(...)`
  - [ ] Save checkpoint validation: `validator.save_validation_report(...)`
  - [ ] Save phase validation: `phase_validator.save_phase_validation(...)`
  - [ ] Generate final dashboard: `dashboard.save_html(...)`

## Phase Transition Decision

- [ ] **Proceed to Phase 2 If:**
  - [ ] `success == True` from phase_validator
  - [ ] All checks in validation report show `passed: true`
  - [ ] No critical errors in error_report
  - [ ] Checkpoint validation shows `all_valid: true`

- [ ] **Investigate If Phase 1 Failed:**
  - [ ] Review failing checks in validation report
  - [ ] Check error_report for critical issues
  - [ ] Review loss trajectory for convergence
  - [ ] Re-run training with adjusted hyperparameters

## Troubleshooting

### Drive Sync Issues
- [ ] Ensure Google Drive authenticated
- [ ] Check '/content/drive/MyDrive/' is accessible
- [ ] Verify checkpoint file is not corrupted

### Metrics Not Detected
- [ ] Check training log format matches regex patterns
- [ ] Verify log has loss/iteration information
- [ ] Test pattern matching: `detector.analyze_log_file('training.log')`

### Validation Failures
- [ ] Review error_report for critical errors
- [ ] Check validation report for specific failures
- [ ] Ensure >= 50 iterations completed
- [ ] Verify loss improved by >= 5%

### Memory Issues
- [ ] Monitor available GPU memory
- [ ] Reduce checkpoint sync frequency
- [ ] Clear cache between syncs
- [ ] Use smaller validation intervals

## Success Criteria Met

When all of the following are true, Phase 1 is complete:

- [ ] ✓ Training converged (`convergence.converged == true`)
- [ ] ✓ Loss improved by ≥5% (`loss_improvement.passed == true`)
- [ ] ✓ No divergence detected (`no_divergence.passed == true`)
- [ ] ✓ Checkpoint valid (`model_loadable.passed == true`)
- [ ] ✓ ≥50 iterations (`min_iterations.passed == true`)
- [ ] ✓ No critical errors (`no_critical_errors.passed == true`)
- [ ] ✓ All validation checks pass (`all_criteria_met == true`)

Ready for Phase 2 → Launch browser integration module