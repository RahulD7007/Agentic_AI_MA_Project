# app/services/file_processor.py

import os
import uuid
import shutil
from pathlib import Path
from typing import Dict, Tuple
from app.config import settings
from loguru import logger


class FileProcessor:
    """Handle file uploads and processing."""

    MIME_TYPES = {
        "application/pdf": "pdf",
        "image/png": "png",
        "image/jpeg": "jpg",
        "image/jpg": "jpg",
        "application/dicom": "dcm",
        "text/csv": "csv",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
        "text/plain": "txt",
    }

    @staticmethod
    def save_uploaded_file(uploaded_file) -> Tuple[str, str, str]:
        """Save an uploaded file and return (path, filename, file_type)."""
        filename = uploaded_file.name
        file_ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        # Generate unique filename
        unique_name = f"{uuid.uuid4().hex[:8]}_{filename}"
        save_path = settings.UPLOAD_DIR / unique_name

        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        logger.info(f"File saved: {save_path}")
        return str(save_path), filename, file_ext

    @staticmethod
    def get_file_type(filename: str) -> str:
        """Determine file type from filename."""
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        return ext

    @staticmethod
    def validate_file(uploaded_file) -> Tuple[bool, str]:
        """Validate uploaded file."""
        filename = uploaded_file.name
        file_ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

        if file_ext not in settings.SUPPORTED_FILE_TYPES:
            return False, f"Unsupported file type: .{file_ext}"

        # Check file size
        file_size_mb = uploaded_file.size / (1024 * 1024)
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            return False, f"File too large: {file_size_mb:.1f}MB (max: {settings.MAX_FILE_SIZE_MB}MB)"

        return True, "File is valid"

    @staticmethod
    def cleanup_old_files(max_age_hours: int = 24):
        """Remove old uploaded files."""
        import time
        current_time = time.time()
        for file_path in settings.UPLOAD_DIR.iterdir():
            if file_path.is_file():
                age_hours = (current_time - file_path.stat().st_mtime) / 3600
                if age_hours > max_age_hours:
                    file_path.unlink()
                    logger.info(f"Cleaned up: {file_path.name}")


file_processor = FileProcessor()