import os
import json
import hashlib
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import logging
import sys

logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(sys.stdout)])
logger = logging.getLogger(__name__)

try:
    from google.colab import auth, drive
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    COLAB_AVAILABLE = True
except ImportError:
    COLAB_AVAILABLE = False


class GoogleDriveSyncManager:
    """Manages checkpoint syncing with Google Drive."""
    
    def __init__(self, colab_mode: bool = False):
        """Initialize Drive sync manager.
        
        Args:
            colab_mode: Whether running in Google Colab environment
        """
        self.colab_mode = colab_mode and COLAB_AVAILABLE
        self.drive_service = None
        self.mounted = False
        self.mount_point = "/content/drive"
        
    def authenticate(self) -> bool:
        """Authenticate with Google Drive.
        
        Returns:
            True if authentication successful, False otherwise
        """
        if not self.colab_mode:
            logger.warning("Not in Colab environment, Drive sync disabled")
            return False
            
        try:
            auth.authenticate_user()
            logger.info("Google Drive authentication successful")
            return True
        except Exception as e:
            logger.error(f"Drive authentication failed: {e}")
            return False
    
    def mount_drive(self) -> bool:
        """Mount Google Drive in Colab.
        
        Returns:
            True if mount successful, False otherwise
        """
        if not self.colab_mode:
            logger.warning("Not in Colab environment, mount skipped")
            return False
            
        try:
            drive.mount(self.mount_point)
            self.mounted = True
            logger.info(f"Drive mounted at {self.mount_point}")
            return True
        except Exception as e:
            logger.error(f"Drive mount failed: {e}")
            return False
    
    def get_drive_path(self, relative_path: str) -> str:
        """Get full path to file on mounted Drive.
        
        Args:
            relative_path: Path relative to /content/drive/MyDrive
            
        Returns:
            Full path to file on mounted Drive
        """
        return f"{self.mount_point}/MyDrive/{relative_path}"
    
    def calculate_file_hash(self, filepath: str, algorithm: str = "sha256") -> str:
        """Calculate hash of file for integrity verification.
        
        Args:
            filepath: Path to file
            algorithm: Hash algorithm (sha256, md5)
            
        Returns:
            Hex digest of file hash
        """
        hash_obj = hashlib.new(algorithm)
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    
    def upload_checkpoint(self, local_path: str, drive_relative_path: str, 
                         verify_integrity: bool = True) -> Tuple[bool, str]:
        """Upload checkpoint to Drive.
        
        Args:
            local_path: Local path to checkpoint
            drive_relative_path: Destination path on Drive
            verify_integrity: Whether to verify after upload
            
        Returns:
            (success: bool, message: str)
        """
        if not Path(local_path).exists():
            return False, f"Local file not found: {local_path}"
        
        try:
            drive_path = self.get_drive_path(drive_relative_path)
            drive_dir = Path(drive_path).parent
            drive_dir.mkdir(parents=True, exist_ok=True)
            
            with open(local_path, "rb") as src:
                with open(drive_path, "wb") as dst:
                    dst.write(src.read())
            
            if verify_integrity:
                local_hash = self.calculate_file_hash(local_path)
                drive_hash = self.calculate_file_hash(drive_path)
                if local_hash != drive_hash:
                    return False, f"Hash mismatch after upload"
            
            logger.info(f"Checkpoint uploaded: {drive_relative_path}")
            return True, f"Uploaded to {drive_relative_path}"
            
        except Exception as e:
            logger.error(f"Upload failed: {e}")
            return False, str(e)
    
    def download_checkpoint(self, drive_relative_path: str, local_path: str,
                           verify_integrity: bool = True) -> Tuple[bool, str]:
        """Download checkpoint from Drive.
        
        Args:
            drive_relative_path: Path on Drive
            local_path: Destination local path
            verify_integrity: Whether to verify after download
            
        Returns:
            (success: bool, message: str)
        """
        try:
            drive_path = self.get_drive_path(drive_relative_path)
            if not Path(drive_path).exists():
                return False, f"File not found on Drive: {drive_relative_path}"
            
            local_dir = Path(local_path).parent
            local_dir.mkdir(parents=True, exist_ok=True)
            
            with open(drive_path, "rb") as src:
                with open(local_path, "wb") as dst:
                    dst.write(src.read())
            
            if verify_integrity:
                drive_hash = self.calculate_file_hash(drive_path)
                local_hash = self.calculate_file_hash(local_path)
                if drive_hash != local_hash:
                    return False, f"Hash mismatch after download"
            
            logger.info(f"Checkpoint downloaded: {drive_relative_path}")
            return True, f"Downloaded from {drive_relative_path}"
            
        except Exception as e:
            logger.error(f"Download failed: {e}")
            return False, str(e)
    
    def sync_metrics_to_drive(self, metrics: Dict, drive_relative_path: str) -> Tuple[bool, str]:
        """Sync training metrics JSON to Drive.
        
        Args:
            metrics: Metrics dictionary
            drive_relative_path: Destination path on Drive
            
        Returns:
            (success: bool, message: str)
        """
        try:
            drive_path = self.get_drive_path(drive_relative_path)
            drive_dir = Path(drive_path).parent
            drive_dir.mkdir(parents=True, exist_ok=True)
            
            with open(drive_path, "w") as f:
                json.dump(metrics, f, indent=2)
            
            logger.info(f"Metrics synced to {drive_relative_path}")
            return True, f"Metrics synced"
            
        except Exception as e:
            logger.error(f"Metrics sync failed: {e}")
            return False, str(e)
    
    def list_drive_checkpoints(self, drive_dir: str) -> List[str]:
        """List checkpoints in Drive directory.
        
        Args:
            drive_dir: Directory path on Drive
            
        Returns:
            List of checkpoint filenames
        """
        try:
            drive_path = self.get_drive_path(drive_dir)
            if not Path(drive_path).exists():
                return []
            return [f.name for f in Path(drive_path).iterdir() if f.is_file()]
        except Exception as e:
            logger.error(f"List failed: {e}")
            return []