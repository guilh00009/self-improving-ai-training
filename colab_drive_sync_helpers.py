import os
import json
import shutil
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ColabDriveSyncHelper:
    
    def __init__(self, drive_base_path="/content/drive/MyDrive/self_improving_ai"):
        self.drive_base = Path(drive_base_path)
        self.checkpoints_dir = self.drive_base / "checkpoints" / "colab_run"
        self.results_dir = self.drive_base / "results"
        self.results_dir.mkdir(parents=True, exist_ok=True)
    
    def mount_drive(self):
        """Mount Google Drive in Colab."""
        try:
            from google.colab import drive
            drive.mount('/content/drive', force_remount=True)
            logger.info("✓ Google Drive mounted successfully")
            return True
        except Exception as e:
            logger.error(f"✗ Failed to mount Drive: {e}")
            return False
    
    def save_checkpoint_to_drive(self, checkpoint_path, checkpoint_name="checkpoint"):
        """Save checkpoint to Google Drive with metadata."""
        try:
            checkpoint_path = Path(checkpoint_path)
            drive_checkpoint_dir = self.checkpoints_dir / checkpoint_name
            drive_checkpoint_dir.mkdir(parents=True, exist_ok=True)
            
            required_files = ["adapter_config.json", "adapter_model.bin"]
            for file in required_files:
                src = checkpoint_path / file
                dst = drive_checkpoint_dir / file
                if src.exists():
                    shutil.copy2(src, dst)
                    logger.info(f"✓ Saved {file} to Drive")
            
            metadata = {
                "checkpoint_name": checkpoint_name,
                "saved_at": datetime.now().isoformat(),
                "checkpoint_size_mb": sum(
                    (drive_checkpoint_dir / f).stat().st_size 
                    for f in required_files if (drive_checkpoint_dir / f).exists()
                ) / 1024 / 1024
            }
            
            with open(drive_checkpoint_dir / "sync_metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"✓ Checkpoint saved to {drive_checkpoint_dir}")
            return str(drive_checkpoint_dir)
        except Exception as e:
            logger.error(f"✗ Checkpoint save failed: {e}")
            return None
    
    def load_checkpoint_from_drive(self, checkpoint_name, local_path="/tmp/colab_checkpoint"):
        """Load checkpoint from Google Drive to local path."""
        try:
            drive_checkpoint_dir = self.checkpoints_dir / checkpoint_name
            if not drive_checkpoint_dir.exists():
                raise FileNotFoundError(f"Checkpoint not found: {drive_checkpoint_dir}")
            
            local_path = Path(local_path)
            local_path.mkdir(parents=True, exist_ok=True)
            
            required_files = ["adapter_config.json", "adapter_model.bin"]
            for file in required_files:
                src = drive_checkpoint_dir / file
                dst = local_path / file
                if src.exists():
                    shutil.copy2(src, dst)
                    logger.info(f"✓ Loaded {file} from Drive")
            
            logger.info(f"✓ Checkpoint loaded to {local_path}")
            return str(local_path)
        except Exception as e:
            logger.error(f"✗ Checkpoint load failed: {e}")
            return None
    
    def create_results_summary(self, training_history, config, final_metrics):
        """Create comprehensive results summary."""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            summary = {
                "timestamp": timestamp,
                "training_config": config,
                "final_metrics": final_metrics,
                "training_history_length": len(training_history),
                "convergence_metrics": {
                    "initial_loss": training_history[0].get('loss') if training_history else None,
                    "final_loss": training_history[-1].get('loss') if training_history else None,
                    "best_val_loss": min(h.get('val_loss', float('inf')) for h in training_history) if training_history else None,
                    "total_iterations": len(training_history),
                    "convergence_iteration": self._find_convergence_point(training_history)
                }
            }
            
            results_file = self.results_dir / f"summary_{timestamp}.json"
            with open(results_file, 'w') as f:
                json.dump(summary, f, indent=2)
            
            logger.info(f"✓ Results summary saved to {results_file}")
            return summary
        except Exception as e:
            logger.error(f"✗ Results summary creation failed: {e}")
            return None
    
    def _find_convergence_point(self, history, patience=15):
        """Find iteration where model converged."""
        if not history:
            return None
        
        best_loss = float('inf')
        patience_count = 0
        
        for i, entry in enumerate(history):
            val_loss = entry.get('val_loss', float('inf'))
            if val_loss < best_loss:
                best_loss = val_loss
                patience_count = 0
            else:
                patience_count += 1
            
            if patience_count >= patience:
                return i - patience
        
        return len(history)
    
    def sync_logs_to_drive(self, log_file_path):
        """Sync training logs to Drive."""
        try:
            log_file_path = Path(log_file_path)
            if not log_file_path.exists():
                logger.warning(f"Log file not found: {log_file_path}")
                return None
            
            drive_log_dir = self.results_dir / "logs"
            drive_log_dir.mkdir(exist_ok=True)
            dst = drive_log_dir / log_file_path.name
            shutil.copy2(log_file_path, dst)
            
            logger.info(f"✓ Logs synced to {dst}")
            return str(dst)
        except Exception as e:
            logger.error(f"✗ Log sync failed: {e}")
            return None
    
    def list_checkpoints(self):
        """List all saved checkpoints in Drive."""
        try:
            if not self.checkpoints_dir.exists():
                return []
            
            checkpoints = [d.name for d in self.checkpoints_dir.iterdir() if d.is_dir()]
            logger.info(f"✓ Found {len(checkpoints)} checkpoints")
            return checkpoints
        except Exception as e:
            logger.error(f"✗ Failed to list checkpoints: {e}")
            return []
    
    def get_drive_space_info(self):
        """Get Drive space usage information."""
        try:
            import subprocess
            result = subprocess.run(['df', '/content/drive'], capture_output=True, text=True)
            logger.info("Drive space info:\n" + result.stdout)
            return result.stdout
        except Exception as e:
            logger.warning(f"Could not get Drive space info: {e}")
            return None

class ColabResultsRetriever:
    
    def __init__(self, drive_results_path="/content/drive/MyDrive/self_improving_ai/results"):
        self.results_path = Path(drive_results_path)
    
    def prepare_download_package(self, checkpoint_name=None):
        """Prepare results for downloading to local machine."""
        try:
            package_dir = self.results_path / "download_package"
            package_dir.mkdir(exist_ok=True)
            
            package_info = {
                "checkpoint": checkpoint_name,
                "files": []
            }
            
            if checkpoint_name:
                checkpoint_dir = self.results_path / ".." / "checkpoints" / "colab_run" / checkpoint_name
                if checkpoint_dir.exists():
                    for file in checkpoint_dir.glob("*"):
                        dst = package_dir / file.name
                        shutil.copy2(file, dst)
                        package_info["files"].append(file.name)
            
            summary_files = list(self.results_path.glob("summary_*.json"))
            for summary in summary_files[-1:]:
                dst = package_dir / summary.name
                shutil.copy2(summary, dst)
                package_info["files"].append(summary.name)
            
            with open(package_dir / "package_info.json", 'w') as f:
                json.dump(package_info, f, indent=2)
            
            logger.info(f"✓ Download package prepared in {package_dir}")
            return str(package_dir)
        except Exception as e:
            logger.error(f"✗ Download package preparation failed: {e}")
            return None
    
    def generate_download_instructions(self, package_dir):
        """Generate instructions for downloading results."""
        instructions = f"""
DOWNLOADING RESULTS FROM COLAB
==============================

Package location: {package_dir}

To download results:
1. In Colab, click Files icon (left sidebar)
2. Navigate to {package_dir}
3. Select all files
4. Right-click → Download

Alternatively, use this command in terminal:
$ gcloud compute scp --recurse --zone=us-central1-a \\
  colab:/root/{package_dir}/* ./local_results/

Files included:
- adapter_config.json (LoRA configuration)
- adapter_model.bin (LoRA weights)
- summary_TIMESTAMP.json (training metrics)
- package_info.json (metadata)
"""
        return instructions