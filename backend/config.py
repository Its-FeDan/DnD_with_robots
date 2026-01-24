import os
from dotenv import load_dotenv

# Load environment variables from project root
import pathlib
project_root = pathlib.Path(__file__).parent.parent
load_dotenv(project_root / "env.env")

class Config:
    # OpenRouter API
    OPENROUTER_KEY = os.getenv("OPENROUTER_KEY")
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

    # Model Configuration
    GC_MODEL = os.getenv("GC_MODEL", "x-ai/grok-4.1-fast")
    DM_MODEL = os.getenv("DM_MODEL", "x-ai/grok-4.1-fast")
    NPC_MODEL = os.getenv("NPC_MODEL", "x-ai/grok-4.1-fast")
    IMAGE_MODEL = os.getenv("IMAGE_MODEL", "black-forest-labs/flux.2-klein-4b")

    # Game Settings
    MAX_TURNS_HISTORY = 40
    AUTO_SAVE_INTERVAL = 5  # turns

    # Storage Paths (absolute paths)
    _backend_dir = pathlib.Path(__file__).parent
    SAVES_DIR = str(_backend_dir / "storage" / "saves")
    ASSETS_DIR = str(_backend_dir / "storage" / "assets")
    MEMORIES_DIR = str(_backend_dir / "storage" / "memories")

config = Config()
