import torch
import json
from pathlib import Path
from typing import Dict, Tuple, Optional
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class CheckpointValidator:
    """Validates checkpoint integrity and loadability."""
    
    def __init__(self):
        """Initialize checkpoint validator."""
        self.validation_results = {}
    
    def validate_checkpoint_file(self, checkpoint_path: str) -> Tuple[bool, str]:
        """Validate a checkpoint file.
        
        Args:
            checkpoint_path: Path to checkpoint file
            
        Returns:
            (valid: bool, message: str)
        """
        checkpoint_path = Path(checkpoint_path)
        
        if not checkpoint_path.exists():
            return False, f"Checkpoint file not found: {checkpoint_path}"
        
        if checkpoint_path.stat().st_size == 0:
            return False, f"Checkpoint file is empty"
        
        try:
            checkpoint = torch.load(checkpoint_path, map_location="cpu")
            return True, "Checkpoint loaded successfully"
        except Exception as e:
            return False, f"Failed to load checkpoint: {str(e)}"
    
    def validate_checkpoint_structure(self, checkpoint: Dict) -> Tuple[bool, str]:
        """Validate checkpoint structure contains required keys.
        
        Args:
            checkpoint: Loaded checkpoint dictionary
            
        Returns:
            (valid: bool, message: str)
        """
        required_keys = ["model_state_dict", "optimizer_state_dict", "epoch"]
        
        missing_keys = [k for k in required_keys if k not in checkpoint]
        if missing_keys:
            return False, f"Missing required keys: {missing_keys}"
        
        return True, "Checkpoint structure valid"
    
    def validate_model_weights(self, checkpoint: Dict) -> Tuple[bool, str]:
        """Validate model weights for NaN/Inf values.
        
        Args:
            checkpoint: Loaded checkpoint dictionary
            
        Returns:
            (valid: bool, message: str)
        """
        try:
            model_state = checkpoint.get("model_state_dict", {})
            
            for param_name, param in model_state.items():
                if torch.isnan(param).any():
                    return False, f"NaN values found in {param_name}"
                if torch.isinf(param).any():
                    return False, f"Inf values found in {param_name}"
            
            return True, "Model weights valid"
        except Exception as e:
            return False, f"Failed to validate weights: {str(e)}"
    
    def validate_metadata(self, checkpoint: Dict) -> Tuple[bool, str]:
        """Validate checkpoint metadata.
        
        Args:
            checkpoint: Loaded checkpoint dictionary
            
        Returns:
            (valid: bool, message: str)
        """
        try:
            epoch = checkpoint.get("epoch")
            if epoch is None or epoch < 0:
                return False, "Invalid epoch in metadata"
            
            loss = checkpoint.get("loss")
            if loss is not None and (isinstance(loss, (int, float))):
                if loss < 0:
                    return False, "Invalid loss value"
            
            return True, "Metadata valid"
        except Exception as e:
            return False, f"Failed to validate metadata: {str(e)}"
    
    def full_validation(self, checkpoint_path: str) -> Dict:
        """Perform full validation of checkpoint.
        
        Args:
            checkpoint_path: Path to checkpoint file
            
        Returns:
            Validation results dictionary
        """
        results = {
            "checkpoint_path": str(checkpoint_path),
            "file_exists": False,
            "loadable": False,
            "structure_valid": False,
            "weights_valid": False,
            "metadata_valid": False,
            "all_valid": False,
            "messages": []
        }
        
        valid, msg = self.validate_checkpoint_file(checkpoint_path)
        results["file_exists"] = valid
        results["messages"].append(f"File check: {msg}")
        
        if not valid:
            results["all_valid"] = False
            return results
        
        try:
            checkpoint = torch.load(checkpoint_path, map_location="cpu")
            results["loadable"] = True
        except Exception as e:
            results["messages"].append(f"Load failed: {str(e)}")
            return results
        
        valid, msg = self.validate_checkpoint_structure(checkpoint)
        results["structure_valid"] = valid
        results["messages"].append(f"Structure check: {msg}")
        
        if valid:
            valid, msg = self.validate_model_weights(checkpoint)
            results["weights_valid"] = valid
            results["messages"].append(f"Weight check: {msg}")
            
            valid, msg = self.validate_metadata(checkpoint)
            results["metadata_valid"] = valid
            results["messages"].append(f"Metadata check: {msg}")
        
        results["all_valid"] = all([
            results["file_exists"],
            results["loadable"],
            results["structure_valid"],
            results["weights_valid"],
            results["metadata_valid"]
        ])
        
        return results
    
    def save_validation_report(self, results: Dict, output_file: str):
        """Save validation report to JSON file.
        
        Args:
            results: Validation results dictionary
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                json.dump(results, f, indent=2)
            logger.info(f"Validation report saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save validation report: {e}")