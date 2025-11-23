"""Playwright browser automation with safety constraints."""
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class SafeBrowserAPI:
    """Safe browser automation with constraints and safety checks."""
    
    def __init__(
        self,
        whitelisted_domains: List[str],
        headless: bool = True,
        timeout_sec: int = 30,
        max_page_depth: int = 5,
    ):
        """Initialize safe browser API.
        
        Args:
            whitelisted_domains: Allowed domains for navigation
            headless: Run browser in headless mode
            timeout_sec: Timeout per action in seconds
            max_page_depth: Maximum page navigation depth
        """
        self.whitelisted_domains = set(whitelisted_domains)
        self.headless = headless
        self.timeout_sec = timeout_sec
        self.max_page_depth = max_page_depth
        self.page_depth = 0
        self.interaction_history = []
    
    def validate_navigation(self, url: str) -> tuple[bool, Optional[str]]:
        """Validate navigation request.
        
        Returns:
            (is_valid, error_message)
        """
        parsed = urlparse(url)
        domain = parsed.netloc
        
        if domain not in self.whitelisted_domains:
            return False, f"Domain not whitelisted: {domain}"
        
        if self.page_depth >= self.max_page_depth:
            return False, f"Max page depth {self.max_page_depth} exceeded"
        
        return True, None
    
    def validate_action(self, action: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate browser action.
        
        Args:
            action: Action dict with type and coordinates
        
        Returns:
            (is_valid, error_message)
        """
        action_type = action.get("type", "")
        
        if action_type == "click":
            coords = action.get("coordinates", [])
            if len(coords) != 2 or not all(isinstance(c, (int, float)) for c in coords):
                return False, "Invalid click coordinates"
            if not (0 <= coords[0] <= 1920 and 0 <= coords[1] <= 1080):
                return False, "Coordinates out of bounds"
        
        elif action_type == "type":
            text = action.get("text", "")
            if not isinstance(text, str) or len(text) > 1000:
                return False, "Invalid or too long text input"
        
        elif action_type == "scroll":
            delta = action.get("delta", 0)
            if not isinstance(delta, (int, float)):
                return False, "Invalid scroll delta"
        
        return True, None
    
    def log_interaction(self, action: str, status: str):
        """Log browser interaction."""
        self.interaction_history.append({
            "action": action,
            "status": status,
            "depth": self.page_depth,
        })
        logger.info(f"Browser interaction: {action} -> {status}")