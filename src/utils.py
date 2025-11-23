"""Utility functions for the training system."""
import json
import hashlib
from pathlib import Path
from typing import Any, Dict, List
import subprocess

def save_json(data: Dict[str, Any], path: Path, indent: int = 2):
    """Save dictionary to JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=indent, default=str)

def load_json(path: Path) -> Dict[str, Any]:
    """Load dictionary from JSON file."""
    with open(path) as f:
        return json.load(f)

def get_file_hash(path: Path, algorithm: str = 'sha256') -> str:
    """Get hash of file for integrity verification."""
    hash_obj = hashlib.new(algorithm)
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            hash_obj.update(chunk)
    return hash_obj.hexdigest()

def run_command(cmd: str, capture_output: bool = True) -> str:
    """Run shell command and return output."""
    result = subprocess.run(
        cmd, shell=True, capture_output=capture_output, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\nError: {result.stderr}")
    return result.stdout if capture_output else ""

def format_file_size(size_bytes: int) -> str:
    """Format bytes to human-readable size."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f}PB"