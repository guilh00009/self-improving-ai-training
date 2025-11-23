"""Package setup configuration."""
from setuptools import setup, find_packages

setup(
    name="self-improving-ai",
    version="0.1.0",
    description="Self-improving AI training system with browser learning",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "torch>=2.0.0",
        "transformers>=4.30.0",
        "peft>=0.4.0",
        "playwright>=1.40.0",
        "beautifulsoup4>=4.12.0",
        "scrapy>=2.11.0",
        "jinja2>=3.1.0",
        "pydantic>=2.0.0",
        "tensorboard>=2.14.0",
        "pillow>=10.0.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
        "psutil>=5.9.0",
        "requests>=2.31.0",
    ],
    extras_require={
        "gpu": [
            "nvidia-cuda-runtime-cu12",
            "torch-cuda-cu12>=2.0.0",
        ],
        "monitoring": [
            "wandb>=0.15.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
)