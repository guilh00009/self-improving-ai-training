"""
Integration test for monitoring framework modules.
Validates all monitoring components work correctly.
"""

import sys
import json
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)


def test_imports():
    """Test that all monitoring modules import correctly."""
    logger.info("Testing imports...")
    try:
        from src.modules.monitoring import (
            GoogleDriveSyncManager,
            MetricsAggregator,
            ErrorDetector,
            CheckpointValidator,
            AlertSystem,
            PhaseTransitionValidator,
            ExecutionDashboard
        )
        logger.info("✓ All monitoring modules imported successfully")
        return True
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_google_drive_sync():
    """Test GoogleDriveSyncManager initialization."""
    logger.info("\nTesting GoogleDriveSyncManager...")
    try:
        from src.modules.monitoring import GoogleDriveSyncManager
        
        manager = GoogleDriveSyncManager(colab_mode=False)
        assert manager is not None
        logger.info("✓ GoogleDriveSyncManager initialized")
        return True
    except Exception as e:
        logger.error(f"✗ GoogleDriveSyncManager test failed: {e}")
        return False


def test_metrics_aggregator():
    """Test MetricsAggregator functionality."""
    logger.info("\nTesting MetricsAggregator...")
    try:
        from src.modules.monitoring import MetricsAggregator
        import tempfile
        
        aggregator = MetricsAggregator()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write("Iteration 1: loss: 2.5\n")
            f.write("Iteration 2: loss: 2.3\n")
            f.write("Iteration 3: loss: 2.1\n")
            f.write("Iteration 4: loss: 2.0\n")
            f.write("Iteration 5: loss: 1.95\n")
            log_file = f.name
        
        metrics = aggregator.parse_training_log(log_file)
        assert len(metrics["losses"]) > 0
        
        aggregated = aggregator.aggregate_phase_metrics(metrics)
        assert "loss_trajectory" in aggregated
        
        Path(log_file).unlink()
        logger.info("✓ MetricsAggregator working correctly")
        return True
    except Exception as e:
        logger.error(f"✗ MetricsAggregator test failed: {e}")
        return False


def test_error_detector():
    """Test ErrorDetector functionality."""
    logger.info("\nTesting ErrorDetector...")
    try:
        from src.modules.monitoring import ErrorDetector
        import tempfile
        
        detector = ErrorDetector()
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write("2024-01-01 10:00:00 - Training starting\n")
            f.write("2024-01-01 10:01:00 - Iteration 10: loss: 2.5\n")
            f.write("2024-01-01 10:02:00 - CUDA out of memory error\n")
            f.write("2024-01-01 10:03:00 - RuntimeError: cuda device unavailable\n")
            log_file = f.name
        
        errors = detector.analyze_log_file(log_file)
        report = detector.generate_error_report()
        assert report["total_errors"] > 0
        
        critical = detector.get_critical_errors()
        assert len(critical) > 0
        
        Path(log_file).unlink()
        logger.info("✓ ErrorDetector working correctly")
        return True
    except Exception as e:
        logger.error(f"✗ ErrorDetector test failed: {e}")
        return False


def test_checkpoint_validator():
    """Test CheckpointValidator functionality."""
    logger.info("\nTesting CheckpointValidator...")
    try:
        import torch
        from src.modules.monitoring import CheckpointValidator
        import tempfile
        
        validator = CheckpointValidator()
        
        with tempfile.TemporaryDirectory() as tmpdir:
            checkpoint_path = Path(tmpdir) / "checkpoint.pt"
            
            checkpoint = {
                "model_state_dict": {"layer.weight": torch.randn(10, 10)},
                "optimizer_state_dict": {},
                "epoch": 5,
                "loss": 1.5
            }
            torch.save(checkpoint, checkpoint_path)
            
            results = validator.full_validation(str(checkpoint_path))
            assert results["all_valid"] == True
            
            logger.info("✓ CheckpointValidator working correctly")
            return True
    except Exception as e:
        logger.error(f"✗ CheckpointValidator test failed: {e}")
        return False


def test_alert_system():
    """Test AlertSystem functionality."""
    logger.info("\nTesting AlertSystem...")
    try:
        from src.modules.monitoring import AlertSystem, AlertLevel
        
        system = AlertSystem()
        
        def test_callback(alert):
            pass
        
        system.register_callback("test_alert", test_callback)
        system.raise_alert("test_alert", AlertLevel.INFO, "Test message")
        
        assert len(system.alerts) > 0
        
        logger.info("✓ AlertSystem working correctly")
        return True
    except Exception as e:
        logger.error(f"✗ AlertSystem test failed: {e}")
        return False


def test_phase_transition_validator():
    """Test PhaseTransitionValidator functionality."""
    logger.info("\nTesting PhaseTransitionValidator...")
    try:
        from src.modules.monitoring import PhaseTransitionValidator
        
        validator = PhaseTransitionValidator()
        
        metrics = {
            "convergence": {"converged": True, "improvement_rate": 0.001},
            "loss_trajectory": {
                "initial_loss": 2.0,
                "final_loss": 1.8,
                "improvement_percent": 10.0,
                "num_iterations": 100
            },
            "divergence_detected": False,
            "avg_batch_time": 0.5
        }
        
        success, validation = validator.validate_phase_1_completion(
            metrics=metrics,
            checkpoint_valid=True,
            error_report={"critical_count": 0, "total_errors": 0, "by_severity": {}}
        )
        
        assert "checks" in validation
        
        logger.info("✓ PhaseTransitionValidator working correctly")
        return True
    except Exception as e:
        logger.error(f"✗ PhaseTransitionValidator test failed: {e}")
        return False


def test_execution_dashboard():
    """Test ExecutionDashboard functionality."""
    logger.info("\nTesting ExecutionDashboard...")
    try:
        from src.modules.monitoring import ExecutionDashboard
        
        dashboard = ExecutionDashboard("Test Dashboard")
        dashboard.update_metrics({"loss_trajectory": {"final_loss": 1.5}})
        dashboard.update_errors({"total_errors": 0, "critical_count": 0})
        
        html = dashboard.generate_html()
        assert len(html) > 0
        assert "Test Dashboard" in html
        
        status = dashboard.generate_json_status()
        assert "timestamp" in status
        
        logger.info("✓ ExecutionDashboard working correctly")
        return True
    except Exception as e:
        logger.error(f"✗ ExecutionDashboard test failed: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("MONITORING FRAMEWORK INTEGRATION TEST")
    logger.info("=" * 60)
    
    tests = [
        ("Module Imports", test_imports),
        ("GoogleDriveSyncManager", test_google_drive_sync),
        ("MetricsAggregator", test_metrics_aggregator),
        ("ErrorDetector", test_error_detector),
        ("CheckpointValidator", test_checkpoint_validator),
        ("AlertSystem", test_alert_system),
        ("PhaseTransitionValidator", test_phase_transition_validator),
        ("ExecutionDashboard", test_execution_dashboard)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            logger.error(f"Unexpected error in {name}: {e}")
            results.append((name, False))
    
    logger.info("\n" + "=" * 60)
    logger.info("TEST RESULTS SUMMARY")
    logger.info("=" * 60)
    
    passed_count = sum(1 for _, result in results if result)
    total_count = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info("=" * 60)
    logger.info(f"TOTAL: {passed_count}/{total_count} tests passed")
    logger.info("=" * 60)
    
    return all(result for _, result in results)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)