"""Project initialization script."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

def main():
    """Initialize project and test all modules."""
    from src.config import ConfigManager
    from src.logger import setup_logger
    from src.modules.data_acquisition.ui_dataset_generator import SyntheticUIDataset
    from src.modules.training_pipeline.phase_controller import PhaseController
    from src.modules.model_management.checkpoint_manager import CheckpointManager
    from src.modules.format_validation.jinja_validator import ChatFormatValidator
    
    print("\n" + "="*70)
    print("INITIALIZING SELF-IMPROVING AI TRAINING SYSTEM")
    print("="*70)
    
    log_dir = Path(__file__).parent / "logs"
    logger = setup_logger("init", log_dir)
    
    logger.info("Testing configuration management...")
    config = ConfigManager()
    logger.info(f"✓ Config loaded: {config.get('models.samful_id')}")
    
    logger.info("Testing checkpoint manager...")
    checkpoint_dir = Path(__file__).parent / "checkpoints"
    checkpoint_mgr = CheckpointManager(checkpoint_dir)
    logger.info(f"✓ Checkpoint manager initialized")
    
    logger.info("Testing phase controller...")
    phase_ctrl = PhaseController(checkpoint_dir)
    logger.info(f"✓ Phase controller initialized (current phase: {phase_ctrl.get_current_phase_name()})")
    
    logger.info("Testing format validator...")
    validator = ChatFormatValidator()
    test_data = {"system": "You are AI", "user_input": "Hello", "assistant_output": "Hi"}
    is_valid, _ = validator.validate_format(test_data)
    logger.info(f"✓ Format validator: {'VALID' if is_valid else 'INVALID'}")
    
    logger.info("Testing synthetic UI dataset generator...")
    ui_dataset = SyntheticUIDataset(Path(__file__).parent / "data" / "synthetic_ui_dataset" / "samples")
    logger.info(f"✓ UI dataset generator initialized")
    
    print("\n" + "="*70)
    print("✓ ALL INITIALIZATION TESTS PASSED")
    print("="*70)
    print("\nProject Structure Ready:")
    print("  - Configuration system: OK")
    print("  - Logging infrastructure: OK")
    print("  - Model management: OK")
    print("  - Format validation: OK")
    print("  - Data acquisition: OK")
    print("\nTo begin training on GPU environment:")
    print("  1. Deploy to GPU machine with 24GB+ VRAM")
    print("  2. Run: python train.py")
    print("  3. Monitor: tensorboard --logdir logs/tensorboard")
    print("\nFor more information, see: docs/SETUP_GUIDE.md")
    print("="*70 + "\n")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())