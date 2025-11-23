"""4-phase training loop orchestration."""
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import json

logger = logging.getLogger(__name__)

@dataclass
class PhaseMetrics:
    """Metrics for a training phase."""
    phase_number: int
    phase_name: str
    iteration_count: int = 0
    loss: float = 0.0
    accuracy: float = 0.0
    timestamp: str = ""
    
    def __post_init__(self):
        """Set timestamp if not provided."""
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()

class PhaseController:
    """Orchestrates 4-phase training cycle."""
    
    PHASES = {
        1: "UI Training",
        2: "Evaluation",
        3: "Browser Learning",
        4: "Knowledge Consolidation",
    }
    
    def __init__(self, checkpoint_dir: Path, max_interactions: int = 150):
        """Initialize phase controller.
        
        Args:
            checkpoint_dir: Directory for saving checkpoints
            max_interactions: Maximum interactions per cycle
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.max_interactions = max_interactions
        self.current_phase = 1
        self.cycle_id = 0
        self.metrics_history = []
        self.non_improving_count = 0
        self.best_metric = 0.0
    
    def get_current_phase_name(self) -> str:
        """Get name of current phase."""
        return self.PHASES.get(self.current_phase, "Unknown")
    
    def should_advance_phase(self, threshold: float, current_metric: float) -> bool:
        """Check if current phase threshold is met.
        
        Args:
            threshold: Metric threshold for phase advancement
            current_metric: Current phase metric value
        
        Returns:
            True if threshold is met
        """
        return current_metric >= threshold
    
    def should_terminate_early(self) -> bool:
        """Check convergence detection: terminate if 15+ non-improving iterations."""
        return self.non_improving_count >= 15
    
    def log_metrics(self, iteration: int, loss: float, accuracy: float):
        """Log iteration metrics and update convergence tracking."""
        metrics = PhaseMetrics(
            phase_number=self.current_phase,
            phase_name=self.get_current_phase_name(),
            iteration_count=iteration,
            loss=loss,
            accuracy=accuracy,
        )
        
        self.metrics_history.append(asdict(metrics))
        
        if accuracy > self.best_metric:
            self.best_metric = accuracy
            self.non_improving_count = 0
        else:
            self.non_improving_count += 1
        
        logger.info(
            f"Phase {self.current_phase} Iter {iteration}: "
            f"Loss={loss:.4f}, Accuracy={accuracy:.4f}, "
            f"Non-improving={self.non_improving_count}"
        )
    
    def advance_phase(self):
        """Advance to next phase."""
        if self.current_phase < 4:
            self.current_phase += 1
            logger.info(f"Advanced to Phase {self.current_phase}: {self.get_current_phase_name()}")
        else:
            logger.info("All phases complete")
    
    def save_cycle_state(self, cycle_id: int):
        """Save cycle state for recovery."""
        self.cycle_id = cycle_id
        state = {
            "cycle_id": cycle_id,
            "current_phase": self.current_phase,
            "metrics_history": self.metrics_history,
            "best_metric": self.best_metric,
            "non_improving_count": self.non_improving_count,
            "timestamp": datetime.now().isoformat(),
        }
        
        state_file = self.checkpoint_dir / f"cycle_{cycle_id}_state.json"
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)
        logger.info(f"Cycle state saved to {state_file}")