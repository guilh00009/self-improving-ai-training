import os
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import random
import logging
import sys
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path('/app/self_improving_ai_2153')
DATA_DIR = PROJECT_ROOT / 'data' / 'synthetic_ui_dataset'
DATA_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)

def create_simulated_screenshot(task_type, task_id):
    """Create a simulated UI screenshot matching UI-TARS format."""
    img = Image.new('RGB', (256, 256), color='white')
    draw = ImageDraw.Draw(img)
    
    color_map = {
        'form': (200, 220, 255),
        'navigation': (200, 255, 200),
        'search': (255, 255, 200),
        'element': (255, 220, 200)
    }
    
    bg_color = color_map.get(task_type, (240, 240, 240))
    draw.rectangle([0, 0, 256, 256], fill=bg_color)
    
    draw.rectangle([10, 10, 246, 50], outline='black', width=2)
    draw.text((20, 20), f'Task {task_id}', fill='black')
    
    if task_type == 'form':
        draw.rectangle([30, 70, 226, 95], outline='gray', width=1)
        draw.rectangle([30, 110, 226, 135], outline='gray', width=1)
        draw.rectangle([30, 150, 226, 190], outline='blue', width=2)
    elif task_type == 'navigation':
        draw.rectangle([30, 70, 100, 95], outline='green', width=2)
        draw.rectangle([156, 70, 226, 95], outline='green', width=2)
        draw.line([50, 110, 206, 110], fill='gray', width=1)
        draw.line([50, 115, 206, 115], fill='gray', width=1)
    elif task_type == 'search':
        draw.rectangle([30, 70, 226, 95], outline='gray', width=1)
        draw.rectangle([30, 120, 226, 180], outline='lightgray', width=1)
    elif task_type == 'element':
        for i in range(3):
            for j in range(3):
                x = 40 + i * 70
                y = 80 + j * 50
                draw.rectangle([x, y, x+50, y+35], outline='purple', width=2)
    
    img_array = np.array(img, dtype=np.uint8)
    return img_array

def generate_form_example(example_id):
    """Generate form interaction example."""
    form_actions = [
        ('text_input', [50, 80]),
        ('text_input', [50, 120]),
        ('dropdown_select', [130, 150]),
        ('checkbox_toggle', [50, 160]),
        ('button_click', [130, 190])
    ]
    
    action_sequence = []
    for action_type, coords in form_actions:
        action_sequence.append({
            'action_type': action_type,
            'target': f'{action_type}_element_{len(action_sequence)}',
            'coordinates': coords
        })
    
    task_descriptions = [
        'Fill out registration form with name, email, and preferences',
        'Complete login form with username and password',
        'Submit contact form with message',
        'Fill survey form and select options',
        'Update user profile with new information'
    ]
    
    return {
        'screenshot': create_simulated_screenshot('form', example_id).tolist(),
        'task_description': random.choice(task_descriptions),
        'action_sequence': action_sequence,
        'expected_result': 'Form submitted successfully'
    }

def generate_navigation_example(example_id):
    """Generate navigation interaction example."""
    nav_actions = [
        ('scroll_down', [128, 150]),
        ('click_link', [80, 70]),
        ('scroll_up', [128, 100])
    ]
    
    action_sequence = []
    for action_type, coords in nav_actions:
        action_sequence.append({
            'action_type': action_type,
            'target': f'{action_type}_element_{len(action_sequence)}',
            'coordinates': coords
        })
    
    task_descriptions = [
        'Navigate to product details page',
        'Scroll through product listings',
        'Click back button to return to previous page',
        'Navigate through website menu',
        'Jump to different sections of the page'
    ]
    
    return {
        'screenshot': create_simulated_screenshot('navigation', example_id).tolist(),
        'task_description': random.choice(task_descriptions),
        'action_sequence': action_sequence,
        'expected_result': 'Navigation completed to target page'
    }

def generate_search_example(example_id):
    """Generate search interaction example."""
    search_actions = [
        ('type_search', [128, 80]),
        ('click_search_button', [180, 80]),
        ('scroll_results', [128, 150]),
        ('click_result', [130, 130])
    ]
    
    action_sequence = []
    for action_type, coords in search_actions:
        action_sequence.append({
            'action_type': action_type,
            'target': f'{action_type}_element_{len(action_sequence)}',
            'coordinates': coords
        })
    
    task_descriptions = [
        'Search for laptop and filter by price',
        'Find nearest restaurant and view details',
        'Search for flight tickets and select one',
        'Look up product reviews and ratings',
        'Search documentation and navigate results'
    ]
    
    return {
        'screenshot': create_simulated_screenshot('search', example_id).tolist(),
        'task_description': random.choice(task_descriptions),
        'action_sequence': action_sequence,
        'expected_result': 'Search completed and result selected'
    }

def generate_element_example(example_id):
    """Generate element interaction example."""
    element_actions = [
        ('hover_element', [65, 97]),
        ('click_element', [135, 97]),
        ('double_click_element', [205, 97])
    ]
    
    action_sequence = []
    for action_type, coords in element_actions:
        action_sequence.append({
            'action_type': action_type,
            'target': f'element_{len(action_sequence)}',
            'coordinates': coords
        })
    
    task_descriptions = [
        'Click on visual UI elements to interact with interface',
        'Identify and click specific buttons on webpage',
        'Select and interact with menu items',
        'Hover over elements to reveal tooltips',
        'Click on images or icons to view details'
    ]
    
    return {
        'screenshot': create_simulated_screenshot('element', example_id).tolist(),
        'task_description': random.choice(task_descriptions),
        'action_sequence': action_sequence,
        'expected_result': 'Element interaction successful'
    }

def generate_all_examples():
    """Generate all synthetic UI examples."""
    logger.info("Starting synthetic UI dataset generation...")
    
    all_examples = []
    example_id = 0
    
    for _ in range(50):
        all_examples.append(generate_form_example(example_id))
        example_id += 1
    
    for _ in range(45):
        all_examples.append(generate_navigation_example(example_id))
        example_id += 1
    
    for _ in range(35):
        all_examples.append(generate_search_example(example_id))
        example_id += 1
    
    for _ in range(50):
        all_examples.append(generate_element_example(example_id))
        example_id += 1
    
    logger.info(f"Generated {len(all_examples)} examples")
    return all_examples

def validate_examples(examples):
    """Validate dataset structure."""
    logger.info("Validating dataset structure...")
    
    required_fields = {'screenshot', 'task_description', 'action_sequence', 'expected_result'}
    action_fields = {'action_type', 'target', 'coordinates'}
    
    issues = []
    
    for idx, example in enumerate(examples):
        if not isinstance(example, dict):
            issues.append(f"Example {idx}: not a dictionary")
            continue
        
        if not required_fields.issubset(example.keys()):
            missing = required_fields - set(example.keys())
            issues.append(f"Example {idx}: missing fields {missing}")
        
        if isinstance(example.get('screenshot'), list):
            screenshot_shape = (len(example['screenshot']), len(example['screenshot'][0]) if example['screenshot'] else 0, len(example['screenshot'][0][0]) if example['screenshot'] and example['screenshot'][0] else 0)
            if screenshot_shape != (256, 256, 3):
                issues.append(f"Example {idx}: invalid screenshot shape {screenshot_shape}")
        
        if not isinstance(example.get('task_description'), str) or len(example['task_description']) == 0:
            issues.append(f"Example {idx}: invalid task_description")
        
        if not isinstance(example.get('action_sequence'), list):
            issues.append(f"Example {idx}: action_sequence not a list")
        else:
            for action_idx, action in enumerate(example['action_sequence']):
                if not isinstance(action, dict):
                    issues.append(f"Example {idx}, Action {action_idx}: not a dictionary")
                elif not action_fields.issubset(action.keys()):
                    missing = action_fields - set(action.keys())
                    issues.append(f"Example {idx}, Action {action_idx}: missing fields {missing}")
    
    if issues:
        logger.warning(f"Validation issues found: {len(issues)}")
        for issue in issues[:10]:
            logger.warning(f"  {issue}")
    else:
        logger.info(f"✓ All {len(examples)} examples passed validation")
    
    return len(issues) == 0

def create_data_splits(examples):
    """Create train/val/test splits."""
    logger.info("Creating train/val/test splits...")
    
    total = len(examples)
    train_size = int(total * 0.7)
    val_size = int(total * 0.2)
    
    indices = list(range(total))
    random.shuffle(indices)
    
    train_indices = indices[:train_size]
    val_indices = indices[train_size:train_size + val_size]
    test_indices = indices[train_size + val_size:]
    
    train_data = [examples[i] for i in train_indices]
    val_data = [examples[i] for i in val_indices]
    test_data = [examples[i] for i in test_indices]
    
    logger.info(f"✓ Train: {len(train_data)} ({len(train_data)/total*100:.1f}%)")
    logger.info(f"✓ Val: {len(val_data)} ({len(val_data)/total*100:.1f}%)")
    logger.info(f"✓ Test: {len(test_data)} ({len(test_data)/total*100:.1f}%)")
    
    return train_data, val_data, test_data

def save_splits(train_data, val_data, test_data):
    """Save data splits to JSON files."""
    logger.info("Saving data splits to JSON files...")
    
    splits = {'train': train_data, 'val': val_data, 'test': test_data}
    
    for split_name, split_data in splits.items():
        filepath = DATA_DIR / f'{split_name}.json'
        with open(filepath, 'w') as f:
            json.dump(split_data, f)
        logger.info(f"✓ Saved {split_name} split: {filepath}")

def create_metadata(all_examples, train_data, val_data, test_data):
    """Create metadata file."""
    logger.info("Creating metadata file...")
    
    action_type_counts = {}
    for example in all_examples:
        for action in example['action_sequence']:
            action_type = action['action_type']
            action_type_counts[action_type] = action_type_counts.get(action_type, 0) + 1
    
    task_desc_lengths = [len(ex['task_description']) for ex in all_examples]
    action_seq_lengths = [len(ex['action_sequence']) for ex in all_examples]
    
    metadata = {
        'total_examples': len(all_examples),
        'train_examples': len(train_data),
        'val_examples': len(val_data),
        'test_examples': len(test_data),
        'train_percentage': round(len(train_data) / len(all_examples) * 100, 1),
        'val_percentage': round(len(val_data) / len(all_examples) * 100, 1),
        'test_percentage': round(len(test_data) / len(all_examples) * 100, 1),
        'action_types_distribution': action_type_counts,
        'screenshot_stats': {
            'shape': [256, 256, 3],
            'dtype': 'uint8',
            'value_range': [0, 255]
        },
        'task_description_stats': {
            'min_length': min(task_desc_lengths),
            'max_length': max(task_desc_lengths),
            'avg_length': round(sum(task_desc_lengths) / len(task_desc_lengths), 1)
        },
        'action_sequence_stats': {
            'min_length': min(action_seq_lengths),
            'max_length': max(action_seq_lengths),
            'avg_length': round(sum(action_seq_lengths) / len(action_seq_lengths), 1)
        },
        'generation_timestamp': datetime.utcnow().isoformat(),
        'random_seed': 42
    }
    
    metadata_file = DATA_DIR / 'metadata.json'
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    logger.info(f"✓ Saved metadata: {metadata_file}")
    
    return metadata

def create_readme():
    """Create dataset README."""
    readme_content = """# Synthetic UI Dataset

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
"""
    
    readme_file = DATA_DIR / 'README.txt'
    with open(readme_file, 'w') as f:
        f.write(readme_content)
    logger.info(f"✓ Saved README: {readme_file}")

def main():
    logger.info("=" * 60)
    logger.info("SYNTHETIC UI DATASET GENERATION")
    logger.info("=" * 60)
    
    all_examples = generate_all_examples()
    
    if not validate_examples(all_examples):
        logger.error("Validation failed!")
        return False
    
    train_data, val_data, test_data = create_data_splits(all_examples)
    save_splits(train_data, val_data, test_data)
    metadata = create_metadata(all_examples, train_data, val_data, test_data)
    create_readme()
    
    logger.info("\n" + "=" * 60)
    logger.info("DATASET GENERATION COMPLETE")
    logger.info("=" * 60)
    logger.info(f"Total examples: {metadata['total_examples']}")
    logger.info(f"Train/Val/Test: {metadata['train_examples']}/{metadata['val_examples']}/{metadata['test_examples']}")
    logger.info(f"Location: {DATA_DIR}")
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)