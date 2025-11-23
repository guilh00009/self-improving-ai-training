import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)


class MetricsAggregator:
    """Aggregates and analyzes training metrics from logs."""
    
    def __init__(self):
        """Initialize metrics aggregator."""
        self.metrics_history = []
        self.loss_trajectory = []
        self.validation_scores = []
        
    def parse_training_log(self, log_file: str) -> Dict:
        """Parse training log and extract metrics.
        
        Args:
            log_file: Path to training log file
            
        Returns:
            Dictionary of extracted metrics
        """
        metrics = {
            "iterations": [],
            "losses": [],
            "learning_rates": [],
            "batch_times": [],
            "timestamps": []
        }
        
        try:
            with open(log_file, "r") as f:
                for line in f:
                    self._extract_metrics_from_line(line, metrics)
        except FileNotFoundError:
            logger.warning(f"Log file not found: {log_file}")
        except Exception as e:
            logger.error(f"Failed to parse log: {e}")
        
        return metrics
    
    def _extract_metrics_from_line(self, line: str, metrics: Dict):
        """Extract metrics from log line using regex patterns.
        
        Args:
            line: Log line
            metrics: Metrics dictionary to update
        """
        iteration_match = re.search(r"iteration[:\s]+(\d+)", line, re.IGNORECASE)
        if iteration_match:
            metrics["iterations"].append(int(iteration_match.group(1)))
        
        loss_match = re.search(r"loss[:\s]+([0-9.]+)", line, re.IGNORECASE)
        if loss_match:
            metrics["losses"].append(float(loss_match.group(1)))
        
        lr_match = re.search(r"lr[:\s]+([0-9.e-]+)", line, re.IGNORECASE)
        if lr_match:
            metrics["learning_rates"].append(float(lr_match.group(1)))
        
        time_match = re.search(r"time[:\s]+([0-9.]+)", line, re.IGNORECASE)
        if time_match:
            metrics["batch_times"].append(float(time_match.group(1)))
    
    def detect_convergence(self, losses: List[float], window: int = 10, 
                          tolerance: float = 0.001) -> Tuple[bool, float]:
        """Detect if training has converged.
        
        Args:
            losses: List of loss values
            window: Number of recent iterations to check
            tolerance: Relative improvement threshold
            
        Returns:
            (converged: bool, improvement_rate: float)
        """
        if len(losses) < window * 2:
            return False, 0.0
        
        recent_avg = sum(losses[-window:]) / window
        prev_avg = sum(losses[-window*2:-window]) / window
        
        improvement = (prev_avg - recent_avg) / (abs(prev_avg) + 1e-6)
        converged = improvement < tolerance
        
        return converged, improvement
    
    def detect_divergence(self, losses: List[float], threshold: float = 2.0) -> bool:
        """Detect if training is diverging (loss increasing rapidly).
        
        Args:
            losses: List of loss values
            threshold: Factor increase to consider divergence
            
        Returns:
            True if divergence detected
        """
        if len(losses) < 2:
            return False
        
        min_loss = min(losses)
        current_loss = losses[-1]
        
        return current_loss > min_loss * threshold
    
    def calculate_loss_trajectory(self, losses: List[float]) -> Dict:
        """Calculate trajectory statistics of loss curve.
        
        Args:
            losses: List of loss values
            
        Returns:
            Dictionary of trajectory metrics
        """
        if not losses:
            return {}
        
        trajectory = {
            "initial_loss": losses[0],
            "final_loss": losses[-1],
            "min_loss": min(losses),
            "max_loss": max(losses),
            "improvement": losses[0] - losses[-1],
            "improvement_percent": ((losses[0] - losses[-1]) / abs(losses[0]) * 100) if losses[0] != 0 else 0,
            "mean_loss": sum(losses) / len(losses),
            "variance": self._calculate_variance(losses),
            "num_iterations": len(losses)
        }
        
        return trajectory
    
    def _calculate_variance(self, values: List[float]) -> float:
        """Calculate variance of values."""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        return sum((x - mean) ** 2 for x in values) / len(values)
    
    def aggregate_phase_metrics(self, metrics: Dict) -> Dict:
        """Aggregate metrics from a training phase.
        
        Args:
            metrics: Raw metrics dictionary
            
        Returns:
            Aggregated phase metrics
        """
        aggregated = {
            "timestamp": datetime.now().isoformat(),
            "total_iterations": len(metrics.get("iterations", [])),
            "loss_trajectory": self.calculate_loss_trajectory(metrics.get("losses", [])),
            "convergence": {
                "converged": False,
                "improvement_rate": 0.0
            },
            "divergence_detected": False,
            "avg_batch_time": sum(metrics.get("batch_times", [])) / len(metrics.get("batch_times", [])) if metrics.get("batch_times") else 0,
            "peak_memory_mb": 0
        }
        
        if metrics.get("losses"):
            converged, rate = self.detect_convergence(metrics["losses"])
            aggregated["convergence"]["converged"] = converged
            aggregated["convergence"]["improvement_rate"] = rate
            aggregated["divergence_detected"] = self.detect_divergence(metrics["losses"])
        
        return aggregated
    
    def save_aggregated_metrics(self, metrics: Dict, output_file: str):
        """Save aggregated metrics to JSON file.
        
        Args:
            metrics: Aggregated metrics dictionary
            output_file: Output file path
        """
        try:
            Path(output_file).parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, "w") as f:
                json.dump(metrics, f, indent=2)
            logger.info(f"Metrics saved to {output_file}")
        except Exception as e:
            logger.error(f"Failed to save metrics: {e}")