# API Reference

## Core Modules

### config.py - ConfigManager

```python
from src.config import ConfigManager

# Initialize
config = ConfigManager()

# Get values with dot notation
batch_size = config.get("training.batch_size")
model_id = config.get("models.samful_id")

# Save defaults
config.save_defaults()
```

### logger.py - Logging

```python
from src.logger import setup_logger, MetricsTracker

# Setup logger
logger = setup_logger("training", log_dir=Path("logs"))

# Track metrics
tracker = MetricsTracker()
tracker.update("loss", 0.5)
tracker.update("accuracy", 0.92)
averages = tracker.get_averages()
```

### training_pipeline/phase_controller.py - PhaseController

```python
from src.modules.training_pipeline.phase_controller import PhaseController

# Initialize
controller = PhaseController(checkpoint_dir=Path("checkpoints"))

# Log metrics
controller.log_metrics(iteration=10, loss=0.3, accuracy=0.85)

# Check phase advancement
if controller.should_advance_phase(threshold=0.75, current_metric=0.80):
    controller.advance_phase()

# Check convergence
if controller.should_terminate_early():
    print("Training converged")

# Save state
controller.save_cycle_state(cycle_id=1)
```

### model_management/lora_trainer.py - LoRA Training

```python
from src.modules.model_management.lora_trainer import LoRATrainer, LoRAConfig, TrainingConfig

# Configure LoRA
lora_config = LoRAConfig(lora_r=8, lora_alpha=16)
trainer = LoRATrainer(lora_config)

# Get PEFT config
peft_config = trainer.get_peft_config()

# Estimate memory
memory_gb = trainer.estimate_memory_usage(model_size=7e9, batch_size=4)
```

### model_management/checkpoint_manager.py - Checkpoints

```python
from src.modules.model_management.checkpoint_manager import CheckpointManager

# Initialize
manager = CheckpointManager(checkpoint_dir=Path("checkpoints"))

# Save checkpoint
path = manager.save_checkpoint(
    model_path="/path/to/model",
    cycle_id=1,
    phase_number=2,
    iteration_count=50,
    metrics={"accuracy": 0.92},
)

# Get best checkpoint
best = manager.get_best_checkpoint(metric="accuracy")

# List all checkpoints
checkpoints = manager.list_checkpoints()
```

### format_validation/jinja_validator.py - Format Validation

```python
from src.modules.format_validation.jinja_validator import ChatFormatValidator

validator = ChatFormatValidator()

# Validate format
is_valid, error = validator.validate_format(output_dict)

# Correct format
corrected = validator.correct_format(output_dict)

# Get metrics
metrics = validator.get_format_integrity_metrics()
```

### data_acquisition/ui_dataset_generator.py - Dataset Generation

```python
from src.modules.data_acquisition.ui_dataset_generator import SyntheticUIDataset

# Initialize
dataset = SyntheticUIDataset(output_dir=Path("data/synthetic_ui_dataset"))

# Generate dataset
dataset.generate_dataset(num_samples=500)
```

### data_acquisition/web_scraper.py - Web Scraping

```python
from src.modules.data_acquisition.web_scraper import SafeScraperAPI

# Initialize with whitelisted domains
scraper = SafeScraperAPI(
    whitelist=["example.com", "github.com"],
    request_delay=1.0
)

# Validate request
is_valid, error = scraper.validate_request(url="https://example.com/page")

# Log activity
scraper.log_scraping_activity(url=url, status="success", log_dir=Path("logs"))
```

### browser_integration/playwright_controller.py - Browser Automation

```python
from src.modules.browser_integration.playwright_controller import SafeBrowserAPI

# Initialize
browser = SafeBrowserAPI(
    whitelisted_domains=["example.com"],
    headless=True,
    timeout_sec=30,
)

# Validate navigation
is_valid, error = browser.validate_navigation(url="https://example.com")

# Validate action
action = {"type": "click", "coordinates": [400, 300]}
is_valid, error = browser.validate_action(action)

# Log interaction
browser.log_interaction(action="click_button", status="success")
```

## Configuration Schema

```yaml
models:
  samful_id: string
  nanochat_id: string
  ui_tars_id: string

training:
  batch_size: int
  learning_rate: float
  num_epochs: int
  max_interactions_per_cycle: int
  lora_r: int
  lora_alpha: int

resources:
  max_gpu_memory_gb: int
  max_ram_usage_gb: int
  device: string (auto|cuda|cpu)

browser:
  headless: bool
  timeout_sec: int
  max_depth: int
  whitelisted_domains: list[string]

data:
  raw_data_dir: string
  processed_data_dir: string
  synthetic_dataset_dir: string
  checkpoint_dir: string

logging:
  log_level: string (DEBUG|INFO|WARNING|ERROR)
  tensorboard_dir: string
  wandb_project: string
  wandb_enabled: bool
```