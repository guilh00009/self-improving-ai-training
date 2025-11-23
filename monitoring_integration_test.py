import sys
import json
import logging
from pathlib import Path
from datetime import datetime

sys.path.insert(0, '/app/self_improving_ai_2153')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

test_results = {
    "timestamp": datetime.now().isoformat(),
    "environment": {
        "python_version": sys.version,
        "test_location": "/app/self_improving_ai_2153"
    },
    "modules_tested": {},
    "summary": {
        "total_tests": 7,
        "passed": 0,
        "failed": 0,
        "errors": []
    }
}

def test_module_import(module_name, module_path):
    try:
        logger.info(f"Testing import: {module_name}")
        if module_name == "google_drive_sync_manager":
            from src.modules.monitoring.google_drive_sync_manager import GoogleDriveSyncManager
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "metrics_aggregator":
            from src.modules.monitoring.metrics_aggregator import MetricsAggregator
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "error_detector":
            from src.modules.monitoring.error_detector import ErrorDetector
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "checkpoint_validator":
            from src.modules.monitoring.checkpoint_validator import CheckpointValidator
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "alert_system":
            from src.modules.monitoring.alert_system import AlertSystem
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "phase_transition_validator":
            from src.modules.monitoring.phase_transition_validator import PhaseTransitionValidator
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
        elif module_name == "execution_dashboard":
            from src.modules.monitoring.execution_dashboard import ExecutionDashboard
            logger.info(f"✓ {module_name} imported successfully")
            test_results["modules_tested"][module_name] = {"status": "PASS", "details": "Module imported"}
            test_results["summary"]["passed"] += 1
            return True
    except Exception as e:
        logger.error(f"✗ {module_name} failed: {str(e)}")
        test_results["modules_tested"][module_name] = {"status": "FAIL", "error": str(e)}
        test_results["summary"]["failed"] += 1
        test_results["summary"]["errors"].append({
            "module": module_name,
            "error": str(e)
        })
        return False

def test_module_instantiation():
    try:
        logger.info("Testing MetricsAggregator instantiation")
        from src.modules.monitoring.metrics_aggregator import MetricsAggregator
        agg = MetricsAggregator()
        logger.info("✓ MetricsAggregator instantiated successfully")
        return True
    except Exception as e:
        logger.error(f"✗ MetricsAggregator instantiation failed: {str(e)}")
        test_results["summary"]["errors"].append({"test": "instantiation", "error": str(e)})
        return False

def test_error_detection():
    try:
        logger.info("Testing ErrorDetector with mock data")
        from src.modules.monitoring.error_detector import ErrorDetector
        detector = ErrorDetector()
        mock_log = "Loss: nan"
        result = detector.check_patterns(mock_log)
        logger.info(f"✓ ErrorDetector pattern check completed: {result}")
        return True
    except Exception as e:
        logger.error(f"✗ ErrorDetector test failed: {str(e)}")
        test_results["summary"]["errors"].append({"test": "error_detection", "error": str(e)})
        return False

def test_alert_system():
    try:
        logger.info("Testing AlertSystem initialization")
        from src.modules.monitoring.alert_system import AlertSystem
        alerts = AlertSystem()
        logger.info("✓ AlertSystem initialized successfully")
        return True
    except Exception as e:
        logger.error(f"✗ AlertSystem test failed: {str(e)}")
        test_results["summary"]["errors"].append({"test": "alert_system", "error": str(e)})
        return False

def main():
    logger.info("=" * 60)
    logger.info("MONITORING INTEGRATION TEST SUITE")
    logger.info("=" * 60)
    
    modules = [
        "google_drive_sync_manager",
        "metrics_aggregator",
        "error_detector",
        "checkpoint_validator",
        "alert_system",
        "phase_transition_validator",
        "execution_dashboard"
    ]
    
    logger.info(f"\nTesting {len(modules)} monitoring modules...")
    for module in modules:
        test_module_import(module, f"/app/self_improving_ai_2153/src/modules/monitoring/{module}.py")
    
    logger.info("\nRunning instantiation tests...")
    test_module_instantiation()
    test_error_detection()
    test_alert_system()
    
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    logger.info(f"Total Tests: {test_results['summary']['total_tests']}")
    logger.info(f"Passed: {test_results['summary']['passed']}")
    logger.info(f"Failed: {test_results['summary']['failed']}")
    logger.info(f"Pass Rate: {(test_results['summary']['passed']/test_results['summary']['total_tests']*100):.1f}%")
    
    if test_results["summary"]["errors"]:
        logger.warning("\nErrors encountered:")
        for error in test_results["summary"]["errors"]:
            logger.warning(f"  - {error}")
    
    results_file = Path('/app/self_improving_ai_2153/monitoring_integration_test_results.json')
    with open(results_file, 'w') as f:
        json.dump(test_results, f, indent=2)
    logger.info(f"\nResults saved to: {results_file}")
    
    return 0 if test_results["summary"]["failed"] == 0 else 1

if __name__ == "__main__":
    sys.exit(main())