import json
from pathlib import Path
from typing import Dict, Tuple, Optional
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class PhaseTransitionValidator:
    """Validates success criteria and gates for phase transitions."""
    
    PHASE_1_SUCCESS_CRITERIA = {
        "convergence": {
            "required": True,
            "description": "Training must show convergence"
        },
        "loss_improvement": {
            "required": True,
            "min_improvement_percent": 5.0,
            "description": "Loss must improve by at least 5%"
        },
        "no_divergence": {
            "required": True,
            "description": "No loss divergence detected"
        },
        "model_loadable": {
            "required": True,
            "description": "Final checkpoint must be loadable"
        },
        "weights_valid": {
            "required": True,
            "description": "Model weights must not contain NaN/Inf"
        },
        "min_iterations": {
            "required": True,
            "min_value": 50,
            "description": "Must complete at least 50 iterations"
        },
        "avg_batch_time_reasonable": {
            "required": True,
            "max_seconds": 60,
            "description": "Average batch time must be reasonable"
        }
    }
    
    def __init__(self):
        """Initialize phase transition validator."""
        self.validation_results = {}
    
    def validate_phase_1_completion(self, metrics: Dict, checkpoint_valid: bool,
                                   error_report: Dict) -> Tuple[bool, Dict]:
        """Validate Phase 1 success criteria.
        
        Args:
            metrics: Aggregated training metrics
            checkpoint_valid: Whether final checkpoint is valid
            error_report: Error report from training
            
        Returns:
            (success: bool, validation_details: Dict)
        """
        validation = {
            "phase": 1,
            "timestamp": str(Path(__file__).stat().st_mtime),
            "checks": {},
            "all_criteria_met": True
        }
        
        convergence = metrics.get("convergence", {})
        check = validation["checks"]["convergence"] = {
            "passed": convergence.get("converged", False),
            "required": True,
            "value": convergence.get("converged")
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        loss_traj = metrics.get("loss_trajectory", {})
        improvement_pct = loss_traj.get("improvement_percent", 0)
        min_improvement = self.PHASE_1_SUCCESS_CRITERIA["loss_improvement"]["min_improvement_percent"]
        check = validation["checks"]["loss_improvement"] = {
            "passed": improvement_pct >= min_improvement,
            "required": True,
            "required_value": min_improvement,
            "actual_value": improvement_pct
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        divergence = metrics.get("divergence_detected", False)
        check = validation["checks"]["no_divergence"] = {
            "passed": not divergence,
            "required": True,
            "value": not divergence
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        check = validation["checks"]["model_loadable"] = {
            "passed": checkpoint_valid,
            "required": True,
            "value": checkpoint_valid
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        critical_errors = error_report.get("critical_count", 0)
        check = validation["checks"]["no_critical_errors"] = {
            "passed": critical_errors == 0,
            "required": True,
            "value": critical_errors
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        iterations = loss_traj.get("num_iterations", 0)
        min_iter = self.PHASE_1_SUCCESS_CRITERIA["min_iterations"]["min_value"]
        check = validation["checks"]["min_iterations"] = {
            "passed": iterations >= min_iter,
            "required": True,
            "required_value": min_iter,
            "actual_value": iterations
        }
        if not check["passed"]:
            validation["all_criteria_met"] = False
        
        return validation["all_criteria_met"], validation
    
    def save_phase_validation(self, validation: Dict, output_file: str):
        """Save phase validation to JSON file.
        
        Args:
            validation: Validation dictionary
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                json.dump(validation, f, indent=2)
            
            if validation["all_criteria_met"]:
                logger.info("✓ Phase 1 success criteria validated")
            else:
                logger.warning("✗ Phase 1 validation failed - see details in report")
            
            logger.info(f"Validation saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save validation: {e}")