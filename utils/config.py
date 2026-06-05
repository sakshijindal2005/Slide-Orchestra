import os

GROQ_API_KEY = "your-groq-api-key-here"
AI_MODEL = "llama-3.3-70b-versatile"
MAX_TOKENS = 1024

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
INDEX_DIR = os.path.join(DATA_DIR, "index")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
INDEX_FILE = os.path.join(INDEX_DIR, "index.json")

APP_TITLE = "Slide Orchestra"
APP_WIDTH = 1000
APP_HEIGHT = 700