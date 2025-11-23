import sys
import json
import logging
from pathlib import Path
from datetime import datetime
import traceback

sys.path.insert(0, '/app/self_improving_ai_2153')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

test_results = {
    "timestamp": datetime.now().isoformat(),
    "summary": {
        "total_modules": 7,
        "passed": 0,
        "failed": 0
    },
    "modules": {}
}

modules_to_test = [
    ("google_drive_sync_manager", "GoogleDriveSyncManager"),
    ("metrics_aggregator", "MetricsAggregator"),
    ("error_detector", "ErrorDetector"),
    ("checkpoint_validator", "CheckpointValidator"),
    ("alert_system", "AlertSystem"),
    ("phase_transition_validator", "PhaseTransitionValidator"),
    ("execution_dashboard", "ExecutionDashboard")
]

for module_name, class_name in modules_to_test:
    try:
        logger.info(f"Testing {module_name}...")
        module_path = f"src.modules.monitoring.{module_name}"
        exec(f"from {module_path} import {class_name}")
        logger.info(f"✓ {module_name} imported successfully")
        test_results["modules"][module_name] = {"status": "PASS", "error": None}
        test_results["summary"]["passed"] += 1
    except Exception as e:
        logger.error(f"✗ {module_name} failed: {str(e)}")
        test_results["modules"][module_name] = {"status": "FAIL", "error": str(e)}
        test_results["summary"]["failed"] += 1

results_file = Path('/app/self_improving_ai_2153/monitoring_integration_test_results.json')
with open(results_file, 'w') as f:
    json.dump(test_results, f, indent=2)

logger.info(f"\n{'='*60}")
logger.info(f"MONITORING INTEGRATION TEST RESULTS")
logger.info(f"{'='*60}")
logger.info(f"Modules Tested: {test_results['summary']['total_modules']}")
logger.info(f"Passed: {test_results['summary']['passed']}")
logger.info(f"Failed: {test_results['summary']['failed']}")
logger.info(f"Pass Rate: {(test_results['summary']['passed']/7)*100:.1f}%")
logger.info(f"\nResults saved to: {results_file}")

sys.exit(0 if test_results["summary"]["failed"] == 0 else 1)