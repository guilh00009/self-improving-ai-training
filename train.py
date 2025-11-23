"""Main training orchestrator script."""
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.config import ConfigManager
from src.logger import setup_logger, log_environment_info

def validate_resources():
    """Validate system resources before training."""
    import psutil
    
    config = ConfigManager()
    required_ram = config.get("resources.max_ram_usage_gb", 8)
    available_ram = psutil.virtual_memory().available / 1e9
    
    if available_ram < required_ram * 0.8:
        logging.error(
            f"Insufficient RAM: {available_ram:.1f}GB available, "
            f"{required_ram}GB required"
        )
        return False
    
    try:
        import torch
        if not torch.cuda.is_available():
            logging.warning("⚠️  GPU not available. Training will be slow.")
            logging.warning("For production: deploy to GPU environment with 24GB+ VRAM")
    except:
        pass
    
    return True

def main():
    """Main training loop."""
    log_dir = Path("/app/self_improving_ai_2153/logs")
    logger = setup_logger("training", log_dir)
    
    logger.info("Starting training orchestrator")
    log_environment_info(logger)
    
    if not validate_resources():
        logger.error("Resource validation failed")
        return 1
    
    config = ConfigManager()
    logger.info(f"Loaded config: {config.get('models.samful_id')}")
    logger.info("Infrastructure ready for training")
    logger.info("To begin training, deploy to GPU environment and run train.py")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())