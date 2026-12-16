# app/config.py

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

class Settings(BaseModel):
    # API Keys
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GROQ_BASE_URL: str = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")

    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    OUTPUT_DIR: Path = BASE_DIR / "outputs"
    LOG_DIR: Path = BASE_DIR / "logs"
    KNOWLEDGE_BASE_DIR: Path = BASE_DIR / "knowledge_base"
    DB_DIR: Path = BASE_DIR / "database"

    # LLM Settings
    LLM_MODEL: str = os.getenv("GROQ_CHAT_MODEL", "openai/gpt-oss-120b")
    VISION_MODEL: str = os.getenv(
        "GROQ_VISION_MODEL", "qwen/qwen3.8-27b"
    )
    EMBEDDING_MODEL: str = os.getenv(
        "LOCAL_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "4096"))

    # Vector Store
    CHROMA_COLLECTION: str = "medical_knowledge"
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    # App Settings
    APP_NAME: str = "Medical AI Assistant"
    APP_VERSION: str = "1.0.0"
    MAX_FILE_SIZE_MB: int = 50
    SUPPORTED_FILE_TYPES: list = [
        "pdf", "png", "jpg", "jpeg", "dcm",
        "csv", "xlsx", "txt", "doc", "docx"
    ]

    class Config:
        env_file = ".env"

    def setup_directories(self):
        for directory in [self.UPLOAD_DIR, self.OUTPUT_DIR,
                          self.LOG_DIR, self.DB_DIR]:
            directory.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.setup_directories()