"""Synthetic UI dataset generation using UI-TARS framework."""
import json
from pathlib import Path
from typing import List, Dict, Any, Tuple
from PIL import Image, ImageDraw
import random
import logging

logger = logging.getLogger(__name__)

class SyntheticUIDataset:
    """Generate synthetic UI interaction datasets for training."""
    
    def __init__(self, output_dir: Path):
        """Initialize UI dataset generator.
        
        Args:
            output_dir: Directory to save generated dataset
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dataset = []
    
    def generate_simple_form_ui(self, image_id: int) -> Tuple[Image.Image, Dict[str, Any]]:
        """Generate simple form UI screenshot."""
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        draw.rectangle([50, 50, 750, 100], outline='black', width=2)
        draw.text((60, 65), "Login Form", fill='black')
        
        draw.rectangle([100, 150, 700, 190], outline='black', width=1)
        draw.text((110, 160), "Username", fill='black')
        
        draw.rectangle([100, 220, 700, 260], outline='black', width=1)
        draw.text((110, 230), "Password", fill='black')
        
        draw.rectangle([300, 320, 500, 370], outline='blue', width=2)
        draw.text((350, 335), "Login", fill='blue')
        
        ui_data = {
            "image_id": image_id,
            "task": "Fill login form with credentials and click login button",
            "actions": [
                {"type": "click", "target": "username_field", "coordinates": [400, 170]},
                {"type": "type", "target": "username_field", "text": "testuser"},
                {"type": "click", "target": "password_field", "coordinates": [400, 240]},
                {"type": "type", "target": "password_field", "text": "password123"},
                {"type": "click", "target": "login_button", "coordinates": [400, 345]},
            ],
            "elements": {
                "username_field": {"bounds": [100, 150, 700, 190], "type": "input"},
                "password_field": {"bounds": [100, 220, 700, 260], "type": "input"},
                "login_button": {"bounds": [300, 320, 500, 370], "type": "button"},
            }
        }
        return img, ui_data
    
    def generate_navigation_ui(self, image_id: int) -> Tuple[Image.Image, Dict[str, Any]]:
        """Generate navigation UI screenshot."""
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='lightgray')
        draw = ImageDraw.Draw(img)
        
        for i, (x, label) in enumerate([(100, "Home"), (250, "About"), (400, "Products"), (550, "Contact")]):
            draw.rectangle([x, 20, x+100, 60], outline='black', width=1, fill='white')
            draw.text((x+10, 30), label, fill='black')
        
        draw.rectangle([50, 100, 750, 500], outline='black', width=1, fill='white')
        draw.text((100, 150), "Welcome to our website", fill='black')
        
        ui_data = {
            "image_id": image_id,
            "task": "Navigate to products page by clicking Products button",
            "actions": [
                {"type": "click", "target": "products_nav", "coordinates": [450, 40]},
            ],
            "elements": {
                "home_nav": {"bounds": [100, 20, 200, 60], "type": "button"},
                "about_nav": {"bounds": [250, 20, 350, 60], "type": "button"},
                "products_nav": {"bounds": [400, 20, 500, 60], "type": "button"},
                "contact_nav": {"bounds": [550, 20, 650, 60], "type": "button"},
            }
        }
        return img, ui_data
    
    def generate_search_ui(self, image_id: int) -> Tuple[Image.Image, Dict[str, Any]]:
        """Generate search UI screenshot."""
        width, height = 800, 600
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        draw.rectangle([100, 50, 700, 100], outline='black', width=2)
        draw.text((110, 65), "Search Bar", fill='gray')
        
        search_results = [
            "Result 1: Machine Learning Basics",
            "Result 2: Deep Learning Guide",
            "Result 3: Neural Networks Explained",
        ]
        
        for i, result in enumerate(search_results):
            y = 150 + i * 80
            draw.rectangle([100, y, 700, y+70], outline='black', width=1)
            draw.text((110, y+10), result, fill='black')
        
        ui_data = {
            "image_id": image_id,
            "task": "Search for 'machine learning' and click first result",
            "actions": [
                {"type": "click", "target": "search_input", "coordinates": [400, 75]},
                {"type": "type", "target": "search_input", "text": "machine learning"},
                {"type": "click", "target": "search_button", "coordinates": [680, 75]},
                {"type": "click", "target": "result_1", "coordinates": [400, 185]},
            ],
            "elements": {
                "search_input": {"bounds": [100, 50, 680, 100], "type": "input"},
                "search_button": {"bounds": [680, 50, 700, 100], "type": "button"},
                "result_1": {"bounds": [100, 150, 700, 220], "type": "link"},
                "result_2": {"bounds": [100, 230, 700, 300], "type": "link"},
                "result_3": {"bounds": [100, 310, 700, 380], "type": "link"},
            }
        }
        return img, ui_data
    
    def generate_dataset(self, num_samples: int = 500):
        """Generate synthetic UI dataset.
        
        Args:
            num_samples: Number of samples to generate
        """
        generators = [
            self.generate_simple_form_ui,
            self.generate_navigation_ui,
            self.generate_search_ui,
        ]
        
        for i in range(num_samples):
            generator = random.choice(generators)
            img, ui_data = generator(i)
            
            img_path = self.output_dir / f"ui_{i:04d}.png"
            img.save(img_path)
            
            self.dataset.append({
                "image_id": i,
                "image_path": str(img_path),
                "task": ui_data["task"],
                "actions": ui_data["actions"],
                "elements": ui_data["elements"],
            })
            
            if (i + 1) % 100 == 0:
                logger.info(f"Generated {i + 1}/{num_samples} UI examples")
        
        self._save_metadata()
    
    def _save_metadata(self):
        """Save dataset metadata to JSON."""
        metadata = {
            "total_samples": len(self.dataset),
            "samples": self.dataset,
        }
        metadata_path = self.output_dir / "dataset_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"Dataset metadata saved to {metadata_path}")