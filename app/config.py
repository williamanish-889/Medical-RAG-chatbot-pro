import os
from dotenv import load_dotenv
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from .env file
load_dotenv()

# Get API key from environment variable
EURI_API_KEY = os.getenv("EURI_API_KEY")
EURI_MODEL = os.getenv("EURI_MODEL", "gpt-4.1-nano")
EURI_TEMPERATURE = os.getenv("EURI_TEMPERATURE", "0.7")

# Validate API key
if not EURI_API_KEY:
    logger.error("EURI_API_KEY not found in environment variables")
    raise ValueError(
        "❌ EURI_API_KEY not found. Please set it in your .env file or environment variables.\n"
        "Steps:\n"
        "1. Create a .env file in the root directory\n"
        "2. Add: EURI_API_KEY=your_api_key_here\n"
        "3. Save and restart the application"
    )

# Validate API key format
if not EURI_API_KEY.startswith("euri-"):
    logger.warning(f"API key format may be invalid. Expected to start with 'euri-' but got: {EURI_API_KEY[:20]}...")

logger.info(f"Configuration loaded. Model: {EURI_MODEL}, Temperature: {EURI_TEMPERATURE}")