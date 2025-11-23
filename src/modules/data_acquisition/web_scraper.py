"""Web scraping module with robots.txt compliance and safety constraints."""
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin, urlparse
import json
import time

logger = logging.getLogger(__name__)

class SafeScraperAPI:
    """Safe web scraper with built-in constraints and compliance."""
    
    def __init__(self, whitelist: List[str], request_delay: float = 1.0):
        """Initialize safe scraper.
        
        Args:
            whitelist: List of allowed domains
            request_delay: Delay between requests in seconds
        """
        self.whitelist = set(whitelist)
        self.request_delay = request_delay
        self.last_request_time = {}
        self.robot_parsers = {}
    
    def is_domain_allowed(self, url: str) -> bool:
        """Check if domain is in whitelist."""
        parsed = urlparse(url)
        domain = parsed.netloc
        return domain in self.whitelist
    
    def is_robots_allowed(self, url: str) -> bool:
        """Check if URL is allowed by robots.txt."""
        parsed = urlparse(url)
        domain = f"{parsed.scheme}://{parsed.netloc}"
        
        if domain not in self.robot_parsers:
            rp = RobotFileParser()
            try:
                rp.set_url(urljoin(domain, '/robots.txt'))
                rp.read()
                self.robot_parsers[domain] = rp
            except Exception as e:
                logger.warning(f"Could not fetch robots.txt for {domain}: {e}")
                return True
        
        return self.robot_parsers[domain].can_fetch("*", url)
    
    def should_rate_limit(self, domain: str) -> float:
        """Check if rate limit should be enforced."""
        if domain not in self.last_request_time:
            self.last_request_time[domain] = 0.0
        
        time_since_last = time.time() - self.last_request_time[domain]
        if time_since_last < self.request_delay:
            return self.request_delay - time_since_last
        return 0.0
    
    def validate_request(self, url: str) -> tuple[bool, Optional[str]]:
        """Validate scraping request.
        
        Returns:
            (is_valid, error_message)
        """
        if not self.is_domain_allowed(url):
            return False, f"Domain not in whitelist: {urlparse(url).netloc}"
        
        if not self.is_robots_allowed(url):
            return False, "URL disallowed by robots.txt"
        
        domain = urlparse(url).netloc
        wait_time = self.should_rate_limit(domain)
        if wait_time > 0:
            time.sleep(wait_time)
        
        self.last_request_time[domain] = time.time()
        return True, None
    
    def log_scraping_activity(self, url: str, status: str, log_dir: Path):
        """Log scraping activity for audit trail."""
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "scraping_audit.json"
        
        activity = {
            "timestamp": time.time(),
            "url": url,
            "status": status,
        }
        
        existing_logs = []
        if log_file.exists():
            with open(log_file) as f:
                existing_logs = json.load(f)
        
        existing_logs.append(activity)
        
        with open(log_file, 'w') as f:
            json.dump(existing_logs, f, indent=2)