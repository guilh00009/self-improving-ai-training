"""Environment validation and resource assessment script."""
import json
import sys
import psutil
from pathlib import Path

def get_environment_info() -> dict:
    """Gather comprehensive environment information."""
    info = {
        "timestamp": str(Path(__file__).resolve().stem),
        "cpu": {
            "cores": psutil.cpu_count(logical=False),
            "threads": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=1),
        },
        "memory": {
            "total_gb": psutil.virtual_memory().total / 1e9,
            "available_gb": psutil.virtual_memory().available / 1e9,
            "used_gb": psutil.virtual_memory().used / 1e9,
            "percent": psutil.virtual_memory().percent,
        },
        "disk": {
            "total_gb": psutil.disk_usage('/app').total / 1e9,
            "available_gb": psutil.disk_usage('/app').free / 1e9,
            "used_gb": psutil.disk_usage('/app').used / 1e9,
            "percent": psutil.disk_usage('/app').percent,
        },
    }
    
    try:
        import torch
        info["pytorch"] = {
            "version": torch.__version__,
            "cuda_available": torch.cuda.is_available(),
            "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        }
        if torch.cuda.is_available():
            info["pytorch"]["devices"] = [
                {
                    "name": torch.cuda.get_device_name(i),
                    "memory_gb": torch.cuda.get_device_properties(i).total_memory / 1e9,
                }
                for i in range(torch.cuda.device_count())
            ]
    except Exception as e:
        info["pytorch"] = {"error": str(e)}
    
    try:
        import transformers
        info["transformers"] = {"version": transformers.__version__}
    except:
        info["transformers"] = {"available": False}
    
    try:
        import peft
        info["peft"] = {"version": peft.__version__}
    except:
        info["peft"] = {"available": False}
    
    try:
        import playwright
        info["playwright"] = {"available": True}
    except:
        info["playwright"] = {"available": False}
    
    return info

def main():
    """Run environment validation."""
    info = get_environment_info()
    
    output_path = Path("/app/self_improving_ai_2153/config/environment_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(info, f, indent=2)
    
    print("\n" + "="*70)
    print("ENVIRONMENT VALIDATION REPORT")
    print("="*70)
    print(f"\nCPU: {info['cpu']['cores']} cores, {info['cpu']['threads']} threads")
    print(f"RAM: {info['memory']['available_gb']:.1f}GB / {info['memory']['total_gb']:.1f}GB available")
    print(f"Disk: {info['disk']['available_gb']:.1f}GB / {info['disk']['total_gb']:.1f}GB available")
    
    if "pytorch" in info and "cuda_available" in info["pytorch"]:
        cuda_status = "✓ AVAILABLE" if info["pytorch"]["cuda_available"] else "✗ NOT AVAILABLE"
        print(f"CUDA: {cuda_status}")
        if info["pytorch"]["cuda_available"]:
            for device in info["pytorch"]["devices"]:
                print(f"  - {device['name']}: {device['memory_gb']:.1f}GB")
    
    print("\n" + "="*70)
    print("⚠️  GPU REQUIREMENT NOTE")
    print("="*70)
    print("This system requires GPU with 24GB+ VRAM for full training.")
    print(f"Current GPU status: {'AVAILABLE' if info.get('pytorch', {}).get('cuda_available') else 'NOT AVAILABLE'}")
    print("\nFor production training, deploy to environment with:")
    print("  - NVIDIA GPU with 24GB+ VRAM (A100/RTX 4090 recommended)")
    print("  - CUDA 11.8+ and cuDNN 8.6+")
    print("  - 64GB+ system RAM")
    print("="*70 + "\n")
    
    with open(output_path) as f:
        print(f"Full report saved to: {output_path}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())