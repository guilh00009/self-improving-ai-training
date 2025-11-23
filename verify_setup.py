import os
import json
from pathlib import Path
import logging
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path('/app/self_improving_ai_2153')

def verify_dataset_files():
    """Verify dataset files exist and contain valid data."""
    logger.info("=" * 70)
    logger.info("DATASET VERIFICATION")
    logger.info("=" * 70)
    
    dataset_dir = PROJECT_ROOT / 'data' / 'synthetic_ui_dataset'
    
    files_to_check = ['train.json', 'val.json', 'test.json', 'metadata.json']
    
    for filename in files_to_check:
        filepath = dataset_dir / filename
        if filepath.exists():
            file_size = filepath.stat().st_size / (1024 * 1024)
            logger.info(f"✓ {filename}: {file_size:.2f} MB")
            
            with open(filepath) as f:
                if filename == 'metadata.json':
                    data = json.load(f)
                    logger.info(f"  Total examples: {data.get('total_examples', 'N/A')}")
                    logger.info(f"  Train/Val/Test: {data.get('train_examples', 'N/A')}/{data.get('val_examples', 'N/A')}/{data.get('test_examples', 'N/A')}")
                else:
                    data = json.load(f)
                    logger.info(f"  Examples in split: {len(data)}")
                    if data:
                        ex = data[0]
                        logger.info(f"  Fields: {list(ex.keys())}")
        else:
            logger.error(f"✗ {filename}: NOT FOUND")
    
    logger.info("")

def verify_config_files():
    """Verify configuration files."""
    logger.info("=" * 70)
    logger.info("CONFIGURATION VERIFICATION")
    logger.info("=" * 70)
    
    config_dir = PROJECT_ROOT / 'config'
    
    files = ['config.yaml', 'training_config.yaml']
    
    for filename in files:
        filepath = config_dir / filename
        if filepath.exists():
            file_size = filepath.stat().st_size / 1024
            logger.info(f"✓ {filename}: {file_size:.2f} KB")
        else:
            logger.error(f"✗ {filename}: NOT FOUND")
    
    logger.info("")

def verify_checkpoint_dirs():
    """Verify checkpoint directories."""
    logger.info("=" * 70)
    logger.info("CHECKPOINT DIRECTORY VERIFICATION")
    logger.info("=" * 70)
    
    checkpoints_dir = PROJECT_ROOT / 'checkpoints'
    
    if checkpoints_dir.exists():
        logger.info(f"✓ Checkpoints directory exists")
        
        for model_dir in checkpoints_dir.iterdir():
            if model_dir.is_dir():
                model_name = model_dir.name
                logger.info(f"\n  Model: {model_name}")
                
                readme = model_dir / 'README.md'
                template = model_dir / 'metadata_template.json'
                gitkeep = model_dir / '.gitkeep'
                
                logger.info(f"    {'✓' if readme.exists() else '✗'} README.md")
                logger.info(f"    {'✓' if template.exists() else '✗'} metadata_template.json")
                logger.info(f"    {'✓' if gitkeep.exists() else '✗'} .gitkeep")
    else:
        logger.error("✗ Checkpoints directory NOT FOUND")
    
    logger.info("")

def main():
    logger.info("\n")
    verify_dataset_files()
    verify_config_files()
    verify_checkpoint_dirs()
    
    logger.info("=" * 70)
    logger.info("VERIFICATION COMPLETE")
    logger.info("=" * 70)
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)