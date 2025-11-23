"""Logging infrastructure with tensorboard and wandb integration."""
import logging
import sys
import json
from pathlib import Path
from typing import Optional
from datetime import datetime
import torch

class MetricsTracker:
    """Track and aggregate training metrics."""
    
    def __init__(self):
        """Initialize metrics tracker."""
        self.metrics = {}
        self.batch_metrics = {}
    
    def update(self, key: str, value: float, batch_size: int = 1):
        """Update metric with value."""
        if key not in self.metrics:
            self.metrics[key] = {"sum": 0.0, "count": 0}
        self.metrics[key]["sum"] += value * batch_size
        self.metrics[key]["count"] += batch_size
    
    def get_averages(self) -> dict:
        """Get averaged metrics."""
        return {
            k: v["sum"] / max(v["count"], 1) 
            for k, v in self.metrics.items()
        }
    
    def reset(self):
        """Reset metrics."""
        self.metrics.clear()

def setup_logger(name: str = "training", log_dir: Optional[Path] = None) -> logging.Logger:
    """Set up comprehensive logging infrastructure.
    
    Args:
        name: Logger name
        log_dir: Directory for log files
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    if logger.handlers:
        return logger
    
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    if log_dir:
        log_dir.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(
            log_dir / f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

def log_environment_info(logger: logging.Logger):
    """Log environment and system information."""
    try:
        import torch
        logger.info(f"PyTorch version: {torch.__version__}")
        logger.info(f"CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            logger.info(f"CUDA device count: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                logger.info(f"  Device {i}: {torch.cuda.get_device_name(i)}")
                logger.info(f"    Memory: {torch.cuda.get_device_properties(i).total_memory / 1e9:.1f}GB")
    except Exception as e:
        logger.warning(f"Could not log environment info: {e}")