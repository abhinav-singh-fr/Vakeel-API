from dotenv import load_dotenv
import os
from pathlib import Path

# Load from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb://localhost:27017/mydb",
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE_MB = 10  # Maximum file size in megabytes
UPLOAD_DIR = "uploads"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 