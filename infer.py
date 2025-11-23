"""Inference and chat interface script."""
import sys
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.logger import setup_logger

def main():
    """Run inference interface."""
    log_dir = Path("/app/self_improving_ai_2153/logs")
    logger = setup_logger("inference", log_dir)
    
    logger.info("Starting inference interface")
    logger.info("Ready for deployment with trained model checkpoints")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())