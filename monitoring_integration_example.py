"""
Example integration of monitoring framework with training pipeline.

This script demonstrates how to integrate all monitoring components
into a training loop and validate Phase 1 completion.
"""

import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

from src.modules.monitoring import (
    GoogleDriveSyncManager,
    MetricsAggregator,
    ErrorDetector,
    CheckpointValidator,
    AlertSystem,
    AlertLevel,
    PhaseTransitionValidator,
    ExecutionDashboard
)


class MonitoredTrainingPipeline:
    """Example of monitoring-integrated training pipeline."""
    
    def __init__(self, output_dir: str = "monitoring_outputs", colab_mode: bool = False):
        """Initialize monitored pipeline.
        
        Args:
            output_dir: Directory for monitoring outputs
            colab_mode: Whether running in Colab
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.sync_manager = GoogleDriveSyncManager(colab_mode=colab_mode)
        self.aggregator = MetricsAggregator()
        self.detector = ErrorDetector()
        self.validator = CheckpointValidator()
        self.alert_system = AlertSystem()
        self.phase_validator = PhaseTransitionValidator()
        self.dashboard = ExecutionDashboard("Monitored Training Pipeline")
        
        logger.info("Monitoring pipeline initialized")
    
    def setup_drive_sync(self) -> bool:
        """Setup Google Drive synchronization.
        
        Returns:
            True if setup successful
        """
        if not self.sync_manager.authenticate():
            logger.warning("Drive authentication failed, continuing without sync")
            return False
        
        if not self.sync_manager.mount_drive():
            logger.warning("Drive mount failed, continuing without sync")
            return False
        
        logger.info("Drive sync ready")
        return True
    
    def monitor_training_iteration(self, iteration: int, metrics: dict):
        """Monitor single training iteration.
        
        Args:
            iteration: Iteration number
            metrics: Iteration metrics (loss, lr, etc.)
        """
        loss = metrics.get("loss", 0.0)
        
        self.dashboard.update_phase_status(
            1, "running",
            {"iteration": iteration, "loss": loss}
        )
        
        if iteration % 10 == 0:
            self.dashboard.save_html(str(self.output_dir / "dashboard.html"))
            logger.info(f"Iteration {iteration}: Loss = {loss:.4f}")
    
    def post_training_validation(self, training_log: str, checkpoint_path: str) -> bool:
        """Validate training completion and Phase 1 success.
        
        Args:
            training_log: Path to training log file
            checkpoint_path: Path to final checkpoint
            
        Returns:
            True if Phase 1 validation passed
        """
        logger.info("=== POST-TRAINING VALIDATION ===")
        
        logger.info("Parsing training metrics...")
        metrics = self.aggregator.parse_training_log(training_log)
        aggregated = self.aggregator.aggregate_phase_metrics(metrics)
        
        logger.info("Analyzing errors...")
        errors = self.detector.analyze_log_file(training_log)
        error_report = self.detector.generate_error_report()
        
        logger.info("Validating checkpoint...")
        checkpoint_results = self.validator.full_validation(checkpoint_path)
        
        logger.info("Checking Phase 1 success criteria...")
        success, validation = self.phase_validator.validate_phase_1_completion(
            metrics=aggregated,
            checkpoint_valid=checkpoint_results["all_valid"],
            error_report=error_report
        )
        
        self.dashboard.update_metrics(aggregated)
        self.dashboard.update_errors(error_report)
        self.dashboard.update_phase_status(
            1,
            "complete" if success else "failed",
            validation
        )
        
        logger.info("\n=== VALIDATION RESULTS ===")
        logger.info(f"Phase 1 Success: {'✓ YES' if success else '✗ NO'}")
        
        for check_name, check_result in validation["checks"].items():
            status = "✓" if check_result["passed"] else "✗"
            logger.info(f"  {status} {check_name}: {check_result}")
        
        self.aggregator.save_aggregated_metrics(aggregated, 
                                               str(self.output_dir / "metrics_summary.json"))
        self.detector.save_error_report(str(self.output_dir / "error_report.json"))
        self.validator.save_validation_report(checkpoint_results,
                                             str(self.output_dir / "checkpoint_validation.json"))
        self.phase_validator.save_phase_validation(validation,
                                                   str(self.output_dir / "phase1_validation.json"))
        self.dashboard.save_html(str(self.output_dir / "dashboard_final.html"))
        self.dashboard.save_json_status(str(self.output_dir / "status_final.json"))
        
        return success


def main():
    """Example usage of monitoring pipeline."""
    import tempfile
    import json
    
    logger.info("Starting monitoring pipeline example")
    
    pipeline = MonitoredTrainingPipeline(output_dir="monitoring_outputs", colab_mode=False)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        log_file = Path(tmpdir) / "training.log"
        checkpoint_file = Path(tmpdir) / "checkpoint.pt"
        
        logger.info("Simulating training...")
        import torch
        
        losses = []
        for iteration in range(100):
            loss = 2.0 * (0.9 ** (iteration / 20))
            losses.append(loss)
            
            if iteration % 10 == 0:
                pipeline.monitor_training_iteration(iteration, {"loss": loss})
        
        log_file.write_text(
            "\n".join([f"Iteration {i}: loss: {l:.4f}" for i, l in enumerate(losses)])
        )
        
        model_state = {
            "layer1.weight": torch.randn(10, 10),
            "layer1.bias": torch.randn(10)
        }
        
        checkpoint = {
            "model_state_dict": model_state,
            "optimizer_state_dict": {},
            "epoch": 10,
            "loss": losses[-1]
        }
        
        torch.save(checkpoint, checkpoint_file)
        
        logger.info("\nValidating Phase 1 completion...")
        success = pipeline.post_training_validation(str(log_file), str(checkpoint_file))
        
        logger.info(f"\n{'='*50}")
        logger.info(f"Final Result: Phase 1 {'PASSED ✓' if success else 'FAILED ✗'}")
        logger.info(f"{'='*50}")
        
        logger.info(f"\nOutputs saved to: {Path('monitoring_outputs').absolute()}")


if __name__ == "__main__":
    main()