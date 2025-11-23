# Synthetic UI Dataset

## Overview
This dataset contains synthetic UI interaction examples for training UI-grounding models.
Generated for Phase 1 training in the self-improving AI system.

## Dataset Statistics
- Total examples: 180
- Training set: 126 examples (70%)
- Validation set: 36 examples (20%)
- Test set: 18 examples (10%)

## Example Structure
Each example is a dictionary containing:
- `screenshot`: 256x256 RGB numpy array (converted to list for JSON)
- `task_description`: String describing the UI interaction task
- `action_sequence`: List of action dictionaries
- `expected_result`: String describing expected outcome

## Action Sequence Format
Each action in the action_sequence contains:
- `action_type`: Type of UI action (click, type, scroll, select, hover, etc.)
- `target`: String identifier for the target element
- `coordinates`: [x, y] pixel coordinates for the action

## Interaction Types
1. **Form Interactions** (50 examples): Form filling, input, dropdowns, checkboxes
2. **Navigation Tasks** (45 examples): Page scrolling, link clicking, back/forward
3. **Search Tasks** (35 examples): Query input, result filtering, selection
4. **Element Interaction** (50 examples): Visual element identification and clicking

## Data Format
- Format: JSON (one example per line or array of examples)
- Screenshot encoding: RGB uint8 arrays (0-255 value range)
- Reproducibility: Generated with random seed 42

## Usage
Load the dataset:
```python
import json
with open('train.json') as f:
    train_data = json.load(f)
```

Convert screenshot lists back to arrays:
```python
import numpy as np
screenshot = np.array(example['screenshot'], dtype=np.uint8)
```

## Files
- `train.json`: Training set (126 examples)
- `val.json`: Validation set (36 examples)
- `test.json`: Test set (18 examples)
- `metadata.json`: Dataset metadata and statistics
- `README.txt`: This file
