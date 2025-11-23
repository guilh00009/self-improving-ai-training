import re
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from enum import Enum
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class ErrorSeverity(Enum):
    """Error severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ErrorDetector:
    """Detects and categorizes training errors from logs."""
    
    ERROR_PATTERNS = {
        "cuda_out_of_memory": {
            "pattern": r"(CUDA out of memory|OutOfMemoryError|RuntimeError.*cuda)",
            "severity": ErrorSeverity.CRITICAL,
            "category": "memory"
        },
        "nan_loss": {
            "pattern": r"(NaN|nan|inf|infinity)",
            "severity": ErrorSeverity.CRITICAL,
            "category": "numerical"
        },
        "device_not_found": {
            "pattern": r"(CUDA device not found|No CUDA capable device|cuda device unavailable)",
            "severity": ErrorSeverity.CRITICAL,
            "category": "hardware"
        },
        "timeout": {
            "pattern": r"(timeout|TimeoutError|Timeout)",
            "severity": ErrorSeverity.HIGH,
            "category": "timeout"
        },
        "file_not_found": {
            "pattern": r"(FileNotFoundError|No such file|not found)",
            "severity": ErrorSeverity.HIGH,
            "category": "io"
        },
        "import_error": {
            "pattern": r"(ImportError|ModuleNotFoundError|No module named)",
            "severity": ErrorSeverity.HIGH,
            "category": "dependency"
        },
        "config_error": {
            "pattern": r"(ConfigError|KeyError|ValueError.*config)",
            "severity": ErrorSeverity.MEDIUM,
            "category": "configuration"
        },
        "loss_divergence": {
            "pattern": r"(divergence|loss.*increasing|exploding|unstable)",
            "severity": ErrorSeverity.MEDIUM,
            "category": "training"
        },
        "checkpoint_error": {
            "pattern": r"(checkpoint.*error|failed to load|corrupt)",
            "severity": ErrorSeverity.MEDIUM,
            "category": "checkpoint"
        },
        "drive_error": {
            "pattern": r"(Drive.*error|Drive.*failed|sync.*failed)",
            "severity": ErrorSeverity.MEDIUM,
            "category": "drive"
        }
    }
    
    def __init__(self):
        """Initialize error detector."""
        self.detected_errors = []
        self.error_counts = {}
    
    def analyze_log_file(self, log_file: str) -> List[Dict]:
        """Analyze log file for errors.
        
        Args:
            log_file: Path to log file
            
        Returns:
            List of detected errors
        """
        errors = []
        
        try:
            with open(log_file, "r") as f:
                lines = f.readlines()
                for line_num, line in enumerate(lines, 1):
                    error = self._detect_error_in_line(line, line_num)
                    if error:
                        errors.append(error)
        except FileNotFoundError:
            logger.warning(f"Log file not found: {log_file}")
        except Exception as e:
            logger.error(f"Failed to analyze log: {e}")
        
        self.detected_errors = errors
        return errors
    
    def _detect_error_in_line(self, line: str, line_num: int) -> Optional[Dict]:
        """Detect error patterns in log line.
        
        Args:
            line: Log line
            line_num: Line number
            
        Returns:
            Error dictionary if found, None otherwise
        """
        for error_type, pattern_info in self.ERROR_PATTERNS.items():
            if re.search(pattern_info["pattern"], line, re.IGNORECASE):
                return {
                    "type": error_type,
                    "severity": pattern_info["severity"].value,
                    "category": pattern_info["category"],
                    "line_number": line_num,
                    "line_content": line.strip(),
                    "timestamp": self._extract_timestamp(line)
                }
        return None
    
    def _extract_timestamp(self, line: str) -> str:
        """Extract timestamp from log line.
        
        Args:
            line: Log line
            
        Returns:
            Timestamp string if found
        """
        timestamp_match = re.search(
            r"(\d{4}-\d{2}-\d{2}[T\s]\d{2}:\d{2}:\d{2})",
            line
        )
        return timestamp_match.group(1) if timestamp_match else None
    
    def get_critical_errors(self) -> List[Dict]:
        """Get all critical severity errors.
        
        Returns:
            List of critical errors
        """
        return [e for e in self.detected_errors 
                if e["severity"] == ErrorSeverity.CRITICAL.value]
    
    def get_errors_by_category(self, category: str) -> List[Dict]:
        """Get errors by category.
        
        Args:
            category: Error category
            
        Returns:
            List of errors in category
        """
        return [e for e in self.detected_errors if e["category"] == category]
    
    def generate_error_report(self) -> Dict:
        """Generate comprehensive error report.
        
        Returns:
            Error report dictionary
        """
        report = {
            "total_errors": len(self.detected_errors),
            "critical_count": len(self.get_critical_errors()),
            "by_severity": {
                "critical": len([e for e in self.detected_errors if e["severity"] == "critical"]),
                "high": len([e for e in self.detected_errors if e["severity"] == "high"]),
                "medium": len([e for e in self.detected_errors if e["severity"] == "medium"]),
                "low": len([e for e in self.detected_errors if e["severity"] == "low"])
            },
            "by_category": {},
            "errors": self.detected_errors
        }
        
        for error in self.detected_errors:
            category = error["category"]
            report["by_category"][category] = report["by_category"].get(category, 0) + 1
        
        return report
    
    def save_error_report(self, output_file: str):
        """Save error report to JSON file.
        
        Args:
            output_file: Output file path
        """
        try:
            report = self.generate_error_report()
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                json.dump(report, f, indent=2)
            logger.info(f"Error report saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save error report: {e}")