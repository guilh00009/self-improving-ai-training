"""Verify all critical dependencies are installed."""
import sys

packages_to_check = [
    ('torch', 'PyTorch'),
    ('transformers', 'Transformers'),
    ('peft', 'PEFT'),
    ('playwright', 'Playwright'),
    ('bs4', 'BeautifulSoup4'),
    ('scrapy', 'Scrapy'),
    ('jinja2', 'Jinja2'),
    ('pydantic', 'Pydantic'),
    ('tensorboard', 'TensorBoard'),
    ('wandb', 'Weights & Biases'),
    ('PIL', 'Pillow'),
    ('yaml', 'PyYAML'),
    ('dotenv', 'python-dotenv'),
    ('psutil', 'psutil'),
    ('requests', 'requests'),
]

print("\n" + "="*70)
print("DEPENDENCY VERIFICATION")
print("="*70 + "\n")

all_installed = True
for module_name, display_name in packages_to_check:
    try:
        module = __import__(module_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"✓ {display_name:30} {version}")
    except ImportError as e:
        print(f"✗ {display_name:30} NOT INSTALLED - {e}")
        all_installed = False

print("\n" + "="*70)
if all_installed:
    print("✓ ALL CRITICAL DEPENDENCIES INSTALLED")
    print("="*70 + "\n")
    sys.exit(0)
else:
    print("✗ SOME DEPENDENCIES MISSING")
    print("="*70 + "\n")
    sys.exit(1)