# app/tools/image_tools.py

import base64
import io
from pathlib import Path
from typing import Dict, Optional
from PIL import Image
import cv2
import numpy as np
from langchain.tools import tool
from loguru import logger


class MedicalImageProcessor:
    """Process medical images for AI analysis."""

    @staticmethod
    def load_and_preprocess(file_path: str) -> Dict:
        """Load and preprocess a medical image."""
        try:
            img = Image.open(file_path)
            result = {
                "format": img.format,
                "size": img.size,
                "mode": img.mode,
                "image": img,
            }

            # Convert to RGB if necessary
            if img.mode != "RGB":
                img = img.convert("RGB")

            result["processed_image"] = img
            return result

        except Exception as e:
            logger.error(f"Image loading error: {e}")
            return {"error": str(e)}

    @staticmethod
    def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
        """Convert PIL Image to base64 string."""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    @staticmethod
    def bytes_to_base64(image_bytes: bytes) -> str:
        """Convert image bytes to base64."""
        return base64.b64encode(image_bytes).decode("utf-8")

    @staticmethod
    def enhance_medical_image(image: Image.Image) -> Image.Image:
        """Enhance medical image for better analysis."""
        img_array = np.array(image)

        # Apply CLAHE for contrast enhancement
        if len(img_array.shape) == 2:
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(img_array)
        else:
            lab = cv2.cvtColor(img_array, cv2.COLOR_RGB2LAB)
            l_channel = lab[:, :, 0]
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            lab[:, :, 0] = clahe.apply(l_channel)
            enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

        return Image.fromarray(enhanced)

    @staticmethod
    def analyze_dicom(file_path: str) -> Dict:
        """Analyze DICOM medical image files."""
        try:
            import pydicom
            ds = pydicom.dcmread(file_path)

            metadata = {
                "patient_name": str(ds.get("PatientName", "N/A")),
                "study_date": str(ds.get("StudyDate", "N/A")),
                "modality": str(ds.get("Modality", "N/A")),
                "body_part": str(ds.get("BodyPartExamined", "N/A")),
                "study_description": str(ds.get("StudyDescription", "N/A")),
                "institution": str(ds.get("InstitutionName", "N/A")),
                "rows": int(ds.get("Rows", 0)),
                "columns": int(ds.get("Columns", 0)),
            }

            # Convert to image
            pixel_array = ds.pixel_array
            if pixel_array.dtype != np.uint8:
                pixel_array = ((pixel_array - pixel_array.min()) /
                               (pixel_array.max() - pixel_array.min()) * 255).astype(np.uint8)

            image = Image.fromarray(pixel_array)
            metadata["image"] = image
            metadata["base64"] = MedicalImageProcessor.image_to_base64(image)

            return metadata

        except Exception as e:
            logger.error(f"DICOM processing error: {e}")
            return {"error": str(e)}


@tool
def process_medical_image(file_path: str) -> str:
    """Process and prepare a medical image for analysis."""
    processor = MedicalImageProcessor()
    result = processor.load_and_preprocess(file_path)
    if "error" in result:
        return f"Error processing image: {result['error']}"
    return f"Image loaded: {result['size'][0]}x{result['size'][1]}, Format: {result['format']}, Mode: {result['mode']}"