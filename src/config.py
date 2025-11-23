"""Configuration management system."""
import os
import json
from pathlib import Path
from typing import Any, Dict, Optional
import yaml
import logging

class ConfigManager:
    """Centralized configuration manager for the training system."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to config.yaml file. Defaults to PROJECT_ROOT/config/config.yaml
        """
        self.project_root = Path(__file__).parent.parent
        self.config_path = Path(config_path) if config_path else self.project_root / "config" / "config.yaml"
        self.config = self._load_config()
        
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file with environment variable overrides."""
        default_config = {
            "models": {
                "samful_id": os.getenv("MODEL_SAMFUL_ID", "Guilherme34/Samful"),
                "nanochat_id": os.getenv("MODEL_NANOCHAT_ID", "Guilherme34/nanochat-retrained-pytorch-duplicated"),
                "ui_tars_id": os.getenv("MODEL_UI_TARS_ID", "ByteDance-Seed/UI-TARS-1.5-7B"),
            },
            "training": {
                "batch_size": int(os.getenv("BATCH_SIZE", "4")),
                "learning_rate": float(os.getenv("LR", "2e-4")),
                "num_epochs": int(os.getenv("NUM_EPOCHS", "3")),
                "max_interactions_per_cycle": int(os.getenv("MAX_INTERACTIONS", "150")),
                "lora_r": int(os.getenv("LORA_R", "8")),
                "lora_alpha": int(os.getenv("LORA_ALPHA", "16")),
            },
            "resources": {
                "max_gpu_memory_gb": int(os.getenv("MAX_GPU_MEM", "24")),
                "max_ram_usage_gb": int(os.getenv("MAX_RAM", "8")),
                "device": os.getenv("DEVICE", "auto"),
            },
            "browser": {
                "headless": os.getenv("HEADLESS", "True").lower() == "true",
                "timeout_sec": int(os.getenv("BROWSER_TIMEOUT", "30")),
                "max_depth": int(os.getenv("MAX_PAGE_DEPTH", "5")),
                "whitelisted_domains": [
                    "example.com",
                    "github.com",
                    "huggingface.co",
                ],
            },
            "data": {
                "raw_data_dir": str(self.project_root / "data" / "raw"),
                "processed_data_dir": str(self.project_root / "data" / "processed"),
                "synthetic_dataset_dir": str(self.project_root / "data" / "synthetic_ui_dataset"),
                "checkpoint_dir": str(self.project_root / "checkpoints"),
            },
            "logging": {
                "log_level": os.getenv("LOG_LEVEL", "INFO"),
                "tensorboard_dir": str(self.project_root / "logs" / "tensorboard"),
                "wandb_project": os.getenv("WANDB_PROJECT", "self-improving-ai"),
                "wandb_enabled": os.getenv("WANDB_ENABLED", "False").lower() == "true",
            },
        }
        
        if self.config_path.exists():
            try:
                with open(self.config_path) as f:
                    yaml_config = yaml.safe_load(f) or {}
                    default_config.update(yaml_config)
            except Exception as e:
                logging.warning(f"Failed to load YAML config: {e}. Using defaults.")
        
        return default_config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-separated key."""
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def save_defaults(self):
        """Save current configuration to config.yaml for reference."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)

config = ConfigManager()