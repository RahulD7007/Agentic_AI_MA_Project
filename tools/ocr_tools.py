# app/tools/ocr_tools.py

from typing import Dict
from PIL import Image
from langchain.tools import tool
from loguru import logger


class MedicalOCR:
    """OCR specifically tuned for medical documents."""

    def __init__(self):
        self._easyocr_reader = None

    @property
    def easyocr_reader(self):
        if self._easyocr_reader is None:
            import easyocr
            self._easyocr_reader = easyocr.Reader(['en'])
        return self._easyocr_reader

    def extract_text_easyocr(self, image_path: str) -> Dict:
        """Extract text from image using EasyOCR."""
        try:
            results = self.easyocr_reader.readtext(image_path)
            extracted = []
            full_text = ""
            for (bbox, text, confidence) in results:
                extracted.append({
                    "text": text,
                    "confidence": confidence,
                    "bbox": bbox,
                })
                full_text += text + " "

            return {
                "full_text": full_text.strip(),
                "details": extracted,
                "num_detections": len(extracted),
            }
        except Exception as e:
            logger.error(f"EasyOCR error: {e}")
            return {"error": str(e)}

    def extract_text_tesseract(self, image_path: str) -> Dict:
        """Extract text using Tesseract OCR."""
        try:
            import pytesseract
            img = Image.open(image_path)
            text = pytesseract.image_to_string(img)
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

            return {
                "full_text": text,
                "word_count": len(text.split()),
                "details": data,
            }
        except Exception as e:
            logger.error(f"Tesseract error: {e}")
            return {"error": str(e)}


@tool
def ocr_medical_document(image_path: str) -> str:
    """Extract text from a scanned medical document or image using OCR."""
    ocr = MedicalOCR()
    result = ocr.extract_text_easyocr(image_path)
    if "error" in result:
        return f"OCR Error: {result['error']}"
    return result["full_text"]