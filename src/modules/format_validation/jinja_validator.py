"""Jinja2 chat format validation and correction."""
import logging
from typing import Dict, Any, Tuple, Optional
import re

logger = logging.getLogger(__name__)

class ChatFormatValidator:
    """Validate and correct Jinja2 chat template format."""
    
    REQUIRED_KEYS = {"system", "user_input", "assistant_output"}
    
    def __init__(self):
        """Initialize format validator."""
        self.valid_count = 0
        self.invalid_count = 0
        self.corrected_count = 0
    
    def validate_format(self, data: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate output against Jinja2 template format.
        
        Args:
            data: Output data to validate
        
        Returns:
            (is_valid, error_message)
        """
        if not isinstance(data, dict):
            return False, "Output must be dictionary"
        
        missing_keys = self.REQUIRED_KEYS - set(data.keys())
        if missing_keys:
            return False, f"Missing required keys: {missing_keys}"
        
        for key in ["system", "user_input", "assistant_output"]:
            if not isinstance(data[key], str):
                return False, f"Field '{key}' must be string, got {type(data[key])}"
        
        self.valid_count += 1
        return True, ""
    
    def correct_format(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Attempt to correct format violations.
        
        Args:
            data: Data with potential format issues
        
        Returns:
            Corrected data dictionary
        """
        if not isinstance(data, dict):
            data = {"assistant_output": str(data)}
        
        corrected = {}
        
        corrected["system"] = str(data.get("system", "You are a helpful AI assistant."))
        corrected["user_input"] = str(data.get("user_input", ""))
        corrected["assistant_output"] = str(data.get("assistant_output", ""))
        
        if self.validate_format(corrected)[0]:
            self.corrected_count += 1
            return corrected
        else:
            self.invalid_count += 1
            return corrected
    
    def get_format_integrity_metrics(self) -> Dict[str, float]:
        """Get format validation metrics."""
        total = self.valid_count + self.invalid_count
        if total == 0:
            return {"valid_percentage": 100.0, "correction_rate": 0.0}
        
        return {
            "valid_percentage": 100 * self.valid_count / total,
            "invalid_percentage": 100 * self.invalid_count / total,
            "correction_rate": 100 * self.corrected_count / total if total > 0 else 0.0,
        }