"""LoRA fine-tuning utilities for efficient model training."""
import logging
from dataclasses import dataclass
from typing import Optional
import torch

logger = logging.getLogger(__name__)

@dataclass
class LoRAConfig:
    """LoRA configuration parameters."""
    lora_r: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.05
    target_modules: list = None
    
    def __post_init__(self):
        """Set defaults for target modules."""
        if self.target_modules is None:
            self.target_modules = ["q_proj", "v_proj", "k_proj", "out_proj"]

@dataclass
class TrainingConfig:
    """Training configuration parameters."""
    learning_rate: float = 2e-4
    batch_size: int = 4
    num_epochs: int = 3
    warmup_ratio: float = 0.1
    weight_decay: float = 0.01
    max_grad_norm: float = 1.0
    gradient_accumulation_steps: int = 1
    mixed_precision: bool = True

class LoRATrainer:
    """Trainer for LoRA-based model fine-tuning."""
    
    def __init__(self, lora_config: Optional[LoRAConfig] = None):
        """Initialize LoRA trainer.
        
        Args:
            lora_config: LoRA configuration
        """
        self.lora_config = lora_config or LoRAConfig()
        logger.info(f"LoRA config: r={self.lora_config.lora_r}, "
                   f"alpha={self.lora_config.lora_alpha}")
    
    def get_peft_config(self):
        """Get PEFT configuration for LoRA initialization."""
        try:
            from peft import LoraConfig, TaskType
            return LoraConfig(
                r=self.lora_config.lora_r,
                lora_alpha=self.lora_config.lora_alpha,
                lora_dropout=self.lora_config.lora_dropout,
                bias="none",
                task_type=TaskType.CAUSAL_LM,
                target_modules=self.lora_config.target_modules,
            )
        except ImportError:
            logger.error("PEFT library not installed")
            raise
    
    def estimate_memory_usage(self, model_size: int, batch_size: int) -> float:
        """Estimate GPU memory needed for training.
        
        Args:
            model_size: Model parameter count
            batch_size: Training batch size
        
        Returns:
            Estimated memory in GB
        """
        base_memory = model_size * 4 / 1e9
        batch_memory = batch_size * 10 / 1e9
        overhead = 2.0
        return base_memory + batch_memory + overhead