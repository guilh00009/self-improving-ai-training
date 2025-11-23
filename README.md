# Self-Improving AI Training System

Automated training system for continuously improving AI models with browser learning capabilities.

## Quick Start

### Installation

```bash
# Clone repository
cd /app/self_improving_ai_2153

# Install dependencies
pip install -r requirements.txt

# For GPU training (recommended)
pip install .[gpu]

# Validate environment
python validate_environment.py
```

### Requirements

- **CPU**: Minimum 4 cores recommended
- **RAM**: 8GB minimum, 64GB recommended for production
- **GPU**: 24GB+ VRAM required for full training (A100/RTX 4090 recommended)
- **Python**: 3.8 or higher
- **Storage**: 100GB+ for model weights and datasets

### Project Structure