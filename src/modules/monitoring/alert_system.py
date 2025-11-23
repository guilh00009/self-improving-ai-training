import json
from pathlib import Path
from typing import Dict, List, Optional, Callable
from datetime import datetime
from enum import Enum
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class AlertLevel(Enum):
    """Alert severity levels."""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


class AlertSystem:
    """Manages alerts and notifications for training issues."""
    
    def __init__(self):
        """Initialize alert system."""
        self.alerts = []
        self.alert_callbacks = {}
    
    def register_callback(self, alert_type: str, callback: Callable):
        """Register callback for alert type.
        
        Args:
            alert_type: Type of alert (e.g., 'oom', 'divergence')
            callback: Function to call when alert triggered
        """
        if alert_type not in self.alert_callbacks:
            self.alert_callbacks[alert_type] = []
        self.alert_callbacks[alert_type].append(callback)
    
    def raise_alert(self, alert_type: str, level: AlertLevel, message: str, 
                    metadata: Optional[Dict] = None):
        """Raise an alert.
        
        Args:
            alert_type: Type of alert
            level: Alert severity level
            message: Alert message
            metadata: Additional metadata
        """
        alert = {
            "timestamp": datetime.now().isoformat(),
            "type": alert_type,
            "level": level.value,
            "message": message,
            "metadata": metadata or {}
        }
        
        self.alerts.append(alert)
        
        if level == AlertLevel.CRITICAL:
            logger.critical(f"[CRITICAL] {alert_type}: {message}")
        elif level == AlertLevel.WARNING:
            logger.warning(f"[WARNING] {alert_type}: {message}")
        else:
            logger.info(f"[INFO] {alert_type}: {message}")
        
        self._trigger_callbacks(alert_type, alert)
    
    def _trigger_callbacks(self, alert_type: str, alert: Dict):
        """Trigger registered callbacks for alert.
        
        Args:
            alert_type: Type of alert
            alert: Alert dictionary
        """
        callbacks = self.alert_callbacks.get(alert_type, [])
        for callback in callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"Callback failed: {e}")
    
    def check_training_metrics(self, metrics: Dict) -> List[Dict]:
        """Check metrics and raise alerts as needed.
        
        Args:
            metrics: Training metrics dictionary
            
        Returns:
            List of raised alerts
        """
        alerts_raised = []
        
        if "loss_trajectory" in metrics:
            loss = metrics["loss_trajectory"]
            
            if loss.get("improvement_percent", 0) < 1:
                alert = {
                    "type": "low_improvement",
                    "level": AlertLevel.WARNING.value,
                    "message": "Training showing low improvement"
                }
                self.raise_alert("low_improvement", AlertLevel.WARNING, 
                               "Training improvement < 1% in recent iterations", loss)
                alerts_raised.append(alert)
            
            if loss.get("final_loss", float('inf')) > loss.get("initial_loss", 0) * 1.5:
                alert = {
                    "type": "divergence",
                    "level": AlertLevel.CRITICAL.value,
                    "message": "Loss diverging significantly"
                }
                self.raise_alert("divergence", AlertLevel.CRITICAL,
                               "Loss increasing beyond baseline", loss)
                alerts_raised.append(alert)
        
        if metrics.get("divergence_detected"):
            self.raise_alert("divergence", AlertLevel.CRITICAL,
                           "Training divergence detected", metrics)
            alerts_raised.append({"type": "divergence", "level": "critical"})
        
        return alerts_raised
    
    def save_alert_log(self, output_file: str):
        """Save alert log to JSON file.
        
        Args:
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                json.dump({
                    "total_alerts": len(self.alerts),
                    "alerts": self.alerts
                }, f, indent=2)
            logger.info(f"Alert log saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save alert log: {e}")