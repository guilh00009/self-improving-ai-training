# nanochat Checkpoints

## Overview
This directory contains training checkpoints for the nanochat model during self-improving AI training.

## Checkpoint Structure
Each checkpoint has:
- Model weights (PyTorch .pt or HuggingFace format)
- Metadata JSON with training info
- Configuration YAML with hyperparameters

## Metadata Fields
- `checkpoint_id`: Unique identifier for the checkpoint
- `model_name`: Name of the model (nanochat)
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
print(f"Checkpoint: {metadata['checkpoint_id']}")
print(f"Interactions: {metadata['interaction_count']}")
```

## Checkpoint Naming Convention
- Format: `nanochat_phase_X_checkpoint_Y`
- Example: `samful_phase_1_checkpoint_1`
- Version: Increment Y for each checkpoint in a phase
