"""Model checkpoint management with versioning and validation."""
import logging
from pathlib import Path
from typing import Dict, Any, Optional
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class CheckpointManager:
    """Manage model checkpoints with versioning and validation."""
    
    def __init__(self, checkpoint_dir: Path):
        """Initialize checkpoint manager.
        
        Args:
            checkpoint_dir: Directory for storing checkpoints
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.checkpoint_dir / "metadata.json"
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Any]:
        """Load checkpoint metadata."""
        if self.metadata_file.exists():
            with open(self.metadata_file) as f:
                return json.load(f)
        return {"checkpoints": []}
    
    def save_checkpoint(
        self,
        model_path: str,
        cycle_id: int,
        phase_number: int,
        iteration_count: int,
        metrics: Dict[str, float],
        model_name: str = "base",
    ) -> Path:
        """Save checkpoint with metadata.
        
        Args:
            model_path: Path to model file
            cycle_id: Current training cycle
            phase_number: Current phase
            iteration_count: Number of iterations
            metrics: Performance metrics
            model_name: Name of the model
        
        Returns:
            Path to saved checkpoint
        """
        checkpoint_name = f"{model_name}_cycle{cycle_id}_phase{phase_number}_iter{iteration_count}"
        checkpoint_path = self.checkpoint_dir / checkpoint_name
        checkpoint_path.mkdir(parents=True, exist_ok=True)
        
        metadata = {
            "checkpoint_name": checkpoint_name,
            "cycle_id": cycle_id,
            "phase_number": phase_number,
            "iteration_count": iteration_count,
            "metrics": metrics,
            "timestamp": datetime.now().isoformat(),
            "model_name": model_name,
        }
        
        self.metadata["checkpoints"].append(metadata)
        
        metadata_path = checkpoint_path / "metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self._save_global_metadata()
        logger.info(f"Checkpoint saved: {checkpoint_path}")
        return checkpoint_path
    
    def _save_global_metadata(self):
        """Save global metadata file."""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def get_best_checkpoint(self, metric: str = "accuracy") -> Optional[Dict[str, Any]]:
        """Get best checkpoint by metric."""
        checkpoints = self.metadata["checkpoints"]
        if not checkpoints:
            return None
        
        return max(
            checkpoints,
            key=lambda c: c["metrics"].get(metric, 0.0)
        )
    
    def list_checkpoints(self) -> list:
        """List all saved checkpoints."""
        return self.metadata["checkpoints"]