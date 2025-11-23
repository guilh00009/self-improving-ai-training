import os
import json
from pathlib import Path
import logging
import sys

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path('/app/self_improving_ai_2153')
CHECKPOINTS_DIR = PROJECT_ROOT / 'checkpoints'

def create_model_checkpoint_dir(model_name):
    """Create checkpoint directory for a model."""
    model_dir = CHECKPOINTS_DIR / model_name
    model_dir.mkdir(parents=True, exist_ok=True)
    logger.info(f"✓ Created directory: {model_dir}")
    
    gitkeep = model_dir / '.gitkeep'
    gitkeep.touch()
    logger.info(f"✓ Created .gitkeep: {gitkeep}")
    
    metadata_template = {
        'checkpoint_id': 'phase_1_initial',
        'model_name': model_name,
        'phase': 'Phase 1: UI Interaction Training',
        'interaction_count': 0,
        'performance_metrics': {
            'eval_loss': None,
            'eval_accuracy': None,
            'form_completion_rate': None,
            'navigation_success_rate': None,
            'search_accuracy': None,
            'element_interaction_accuracy': None
        },
        'training_config': {
            'batch_size': 4,
            'learning_rate': 2e-5,
            'num_epochs': 3,
            'max_interactions': 150,
            'optimizer': 'AdamW',
            'lora_r': 8
        },
        'timestamp': None,
        'git_commit': 'N/A',
        'notes': 'Template for checkpoint metadata. Replace values with actual checkpoint data.'
    }
    
    template_file = model_dir / 'metadata_template.json'
    with open(template_file, 'w') as f:
        json.dump(metadata_template, f, indent=2)
    logger.info(f"✓ Created metadata template: {template_file}")
    
    readme_content = f"""# {model_name} Checkpoints

## Overview
This directory contains training checkpoints for the {model_name} model during self-improving AI training.

## Checkpoint Structure
Each checkpoint has:
- Model weights (PyTorch .pt or HuggingFace format)
- Metadata JSON with training info
- Configuration YAML with hyperparameters

## Metadata Fields
- `checkpoint_id`: Unique identifier for the checkpoint
- `model_name`: Name of the model ({model_name})
- `phase`: Training phase (UI Training, Evaluation, Browser Learning, Knowledge Consolidation)
- `interaction_count`: Number of interactions completed in this checkpoint
- `performance_metrics`: Dictionary of evaluation metrics
- `training_config`: Hyperparameters used for training
- `timestamp`: When checkpoint was created
- `git_commit`: Git commit hash (for reproducibility)
- `notes`: Additional observations or issues

## Performance Metrics
Track these metrics for each checkpoint:
- `eval_loss`: Validation loss
- `eval_accuracy`: Overall accuracy on validation set
- `form_completion_rate`: Success rate on form-filling tasks
- `navigation_success_rate`: Success rate on navigation tasks
- `search_accuracy`: Accuracy on search tasks
- `element_interaction_accuracy`: Accuracy on element interaction tasks

## Phases
1. **Phase 1: UI Interaction Training** - Train on synthetic UI datasets
2. **Phase 2: Evaluation** - Test performance on UI tasks
3. **Phase 3: Browser Learning** - Learn from real-world web interactions
4. **Phase 4: Knowledge Consolidation** - Fine-tune on successful interactions

## Usage
```python
import json
with open('checkpoint_1/metadata.json') as f:
    metadata = json.load(f)
print(f"Checkpoint: {{metadata['checkpoint_id']}}")
print(f"Interactions: {{metadata['interaction_count']}}")
```

## Checkpoint Naming Convention
- Format: `{model_name}_phase_X_checkpoint_Y`
- Example: `samful_phase_1_checkpoint_1`
- Version: Increment Y for each checkpoint in a phase
"""
    
    readme_file = model_dir / 'README.md'
    with open(readme_file, 'w') as f:
        f.write(readme_content)
    logger.info(f"✓ Created README: {readme_file}")

def main():
    logger.info("=" * 70)
    logger.info("CHECKPOINT DIRECTORY SETUP")
    logger.info("=" * 70)
    
    models = ['samful', 'nanochat']
    
    for model in models:
        logger.info(f"\nSetting up checkpoints for: {model}")
        create_model_checkpoint_dir(model)
    
    logger.info("\n" + "=" * 70)
    logger.info("CHECKPOINT SETUP COMPLETE")
    logger.info("=" * 70)
    logger.info(f"Location: {CHECKPOINTS_DIR}")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)