"""
Configuration module for the AI-Based BDD Test Generator.
Loads environment variables and provides configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"

# Ensure output directory exists
OUTPUT_DIR.mkdir(exist_ok=True)

# Groq API Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Browser Configuration
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
BROWSER_TIMEOUT = int(os.getenv("BROWSER_TIMEOUT", "30000"))

# Analysis Configuration
HOVER_DETECTION_DELAY = 500  # ms to wait after hover
POPUP_DETECTION_DELAY = 1000  # ms to wait for popup to appear
MAX_ELEMENTS_TO_ANALYZE = 100  # Limit to prevent overwhelming the page


def validate_config():
    """Validate that required configuration is present."""
    errors = []
    
    if not GROQ_API_KEY:
        errors.append("GROQ_API_KEY is not set. Please add it to your .env file.")
    
    return errors


def get_config_summary():
    """Return a summary of current configuration."""
    return {
        "groq_api_key_set": bool(GROQ_API_KEY),
        "groq_model": GROQ_MODEL,
        "headless": HEADLESS,
        "browser_timeout": BROWSER_TIMEOUT,
        "output_dir": str(OUTPUT_DIR),
    }
