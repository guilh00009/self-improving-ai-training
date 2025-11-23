import os
import sys
import json
import platform
import psutil
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s', handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path('/app/self_improving_ai_2153')

def check_gpu_availability():
    """Check GPU availability."""
    try:
        import torch
        return torch.cuda.is_available(), torch.cuda.device_count() if torch.cuda.is_available() else 0
    except:
        return False, 0

def check_library_imports():
    """Check if critical libraries can be imported."""
    libraries = {
        'transformers': False,
        'torch': False,
        'peft': False,
        'pydantic': False,
        'PIL': False,
        'numpy': False,
        'pandas': False,
        'yaml': False,
        'jinja2': False,
        'playwright': False,
        'beautifulsoup4': False
    }
    
    for lib in list(libraries.keys()):
        try:
            if lib == 'PIL':
                __import__('PIL')
            elif lib == 'beautifulsoup4':
                __import__('bs4')
            elif lib == 'yaml':
                __import__('yaml')
            else:
                __import__(lib)
            libraries[lib] = True
        except ImportError:
            pass
    
    return libraries

def check_project_structure():
    """Verify project structure."""
    required_dirs = [
        'src',
        'src/modules',
        'src/modules/data_acquisition',
        'src/modules/model_management',
        'src/modules/browser_interaction',
        'src/modules/knowledge_integration',
        'config',
        'data',
        'data/synthetic_ui_dataset',
        'checkpoints',
        'logs',
        'docs'
    ]
    
    structure_status = {}
    for dir_path in required_dirs:
        full_path = PROJECT_ROOT / dir_path
        exists = full_path.exists()
        structure_status[dir_path] = exists
    
    return structure_status

def check_config_files():
    """Check configuration files."""
    config_files = {
        'config/config.yaml': (PROJECT_ROOT / 'config/config.yaml').exists(),
        'config/training_config.yaml': (PROJECT_ROOT / 'config/training_config.yaml').exists(),
    }
    
    return config_files

def check_dataset_files():
    """Check dataset files."""
    dataset_files = {
        'data/synthetic_ui_dataset/train.json': (PROJECT_ROOT / 'data/synthetic_ui_dataset/train.json').exists(),
        'data/synthetic_ui_dataset/val.json': (PROJECT_ROOT / 'data/synthetic_ui_dataset/val.json').exists(),
        'data/synthetic_ui_dataset/test.json': (PROJECT_ROOT / 'data/synthetic_ui_dataset/test.json').exists(),
        'data/synthetic_ui_dataset/metadata.json': (PROJECT_ROOT / 'data/synthetic_ui_dataset/metadata.json').exists(),
    }
    
    return dataset_files

def get_system_resources():
    """Get current system resources."""
    cpu_count = psutil.cpu_count(logical=False)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        'cpu_cores': cpu_count,
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_total_gb': round(memory.total / (1024**3), 1),
        'memory_available_gb': round(memory.available / (1024**3), 1),
        'memory_percent': memory.percent,
        'disk_total_gb': round(disk.total / (1024**3), 1),
        'disk_available_gb': round(disk.free / (1024**3), 1),
        'disk_percent': disk.percent
    }

def generate_readiness_report():
    """Generate comprehensive environment readiness report."""
    logger.info("=" * 70)
    logger.info("ENVIRONMENT READINESS REPORT")
    logger.info("=" * 70)
    
    report = {
        'timestamp': datetime.utcnow().isoformat(),
        'system_info': {
            'platform': platform.system(),
            'platform_release': platform.release(),
            'python_version': platform.python_version(),
        },
        'resources': get_system_resources(),
        'gpu_status': {
            'available': check_gpu_availability()[0],
            'device_count': check_gpu_availability()[1]
        },
        'library_status': check_library_imports(),
        'project_structure': check_project_structure(),
        'config_files': check_config_files(),
        'dataset_files': check_dataset_files(),
    }
    
    logger.info("\n[SYSTEM INFORMATION]")
    logger.info(f"Platform: {report['system_info']['platform']} {report['system_info']['platform_release']}")
    logger.info(f"Python: {report['system_info']['python_version']}")
    
    logger.info("\n[RESOURCES]")
    res = report['resources']
    logger.info(f"CPU Cores: {res['cpu_cores']} (utilization: {res['cpu_percent']}%)")
    logger.info(f"Memory: {res['memory_available_gb']}GB / {res['memory_total_gb']}GB ({res['memory_percent']}% used)")
    logger.info(f"Disk: {res['disk_available_gb']}GB / {res['disk_total_gb']}GB ({res['disk_percent']}% used)")
    
    logger.info("\n[GPU STATUS]")
    gpu_status = report['gpu_status']
    if gpu_status['available']:
        logger.info(f"✓ GPU Available: {gpu_status['device_count']} device(s)")
    else:
        logger.warning("✗ NO GPU DETECTED - CPU-only mode")
    
    logger.info("\n[LIBRARY STATUS]")
    lib_status = report['library_status']
    failed_libs = [lib for lib, status in lib_status.items() if not status]
    for lib, status in lib_status.items():
        symbol = "✓" if status else "✗"
        logger.info(f"{symbol} {lib}")
    
    if failed_libs:
        logger.warning(f"\nMissing libraries: {', '.join(failed_libs)}")
    
    logger.info("\n[PROJECT STRUCTURE]")
    proj_status = report['project_structure']
    all_dirs_exist = all(proj_status.values())
    for dir_path, exists in proj_status.items():
        symbol = "✓" if exists else "✗"
        logger.info(f"{symbol} {dir_path}")
    
    logger.info("\n[CONFIGURATION FILES]")
    config_status = report['config_files']
    for file_path, exists in config_status.items():
        symbol = "✓" if exists else "✗"
        logger.info(f"{symbol} {file_path}")
    
    logger.info("\n[DATASET FILES]")
    dataset_status = report['dataset_files']
    for file_path, exists in dataset_status.items():
        symbol = "✓" if exists else "✗"
        logger.info(f"{symbol} {file_path}")
    
    logger.info("\n[READINESS STATUS]")
    all_ready = all([
        all_dirs_exist,
        all(config_status.values()),
        all(dataset_status.values()),
        gpu_status['available'] or res['memory_available_gb'] >= 6.0,
    ])
    
    if all_ready:
        logger.info("✓ Environment READY for training (GPU available)" if gpu_status['available'] else "✓ Environment READY for training (CPU mode)")
    else:
        logger.warning("⚠ Environment has some issues but may still be usable")
    
    logger.info("\n[GPU REQUIREMENTS]")
    if not gpu_status['available']:
        logger.warning("⚠ NO GPU AVAILABLE")
        logger.warning("  Minimum: GPU with 24GB VRAM (A100, RTX 4090, RTX 6000)")
        logger.warning("  Expected Training Time (CPU): 48-96 hours per 150-interaction cycle")
        logger.warning("  Expected Training Time (GPU): 4-8 hours per 150-interaction cycle")
    else:
        logger.info("✓ GPU available - training will be significantly faster")
    
    logger.info("\n[DEPLOYMENT CHECKLIST]")
    logger.info("Before starting training, ensure:")
    logger.info("  ☐ GPU with 24GB+ VRAM available (for optimal performance)")
    logger.info("  ☐ All required libraries installed (especially transformers, torch, peft)")
    logger.info("  ☐ Sufficient disk space for model checkpoints (~50GB for 10 cycles)")
    logger.info("  ☐ Network connectivity for model downloads (HuggingFace)")
    logger.info("  ☐ Environment variables set (HF_TOKEN if needed)")
    
    logger.info("\n" + "=" * 70)
    
    return report

def save_report(report):
    """Save report to JSON file."""
    report_file = PROJECT_ROOT / 'environment_readiness_report.json'
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2)
    logger.info(f"✓ Saved JSON report: {report_file}")

def main():
    report = generate_readiness_report()
    save_report(report)
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)