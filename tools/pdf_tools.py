# app/tools/pdf_tools.py

import io
from pathlib import Path
from typing import Dict, List, Optional
import pdfplumber
import PyPDF2
import fitz  # pymupdf
from langchain.tools import tool
from loguru import logger


class PDFProcessor:
    """Advanced PDF processing for medical documents."""

    @staticmethod
    def extract_text_pdfplumber(file_path: str) -> Dict:
        """Extract text with layout preservation using pdfplumber."""
        result = {
            "text": "",
            "pages": [],
            "tables": [],
            "metadata": {}
        }

        try:
            with pdfplumber.open(file_path) as pdf:
                result["metadata"] = {
                    "num_pages": len(pdf.pages),
                    "file_path": file_path,
                }

                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text() or ""
                    result["pages"].append({
                        "page_num": i + 1,
                        "text": page_text,
                        "width": page.width,
                        "height": page.height,
                    })
                    result["text"] += f"\n--- Page {i+1} ---\n{page_text}"

                    # Extract tables
                    tables = page.extract_tables()
                    for table in tables:
                        result["tables"].append({
                            "page": i + 1,
                            "data": table
                        })

        except Exception as e:
            logger.error(f"PDF extraction error: {e}")
            result["error"] = str(e)

        return result

    @staticmethod
    def extract_text_pymupdf(file_path: str) -> Dict:
        """Extract text using PyMuPDF with image extraction."""
        result = {
            "text": "",
            "pages": [],
            "images": [],
            "metadata": {}
        }

        try:
            doc = fitz.open(file_path)
            result["metadata"] = {
                "num_pages": len(doc),
                "title": doc.metadata.get("title", ""),
                "author": doc.metadata.get("author", ""),
            }

            for i, page in enumerate(doc):
                text = page.get_text()
                result["pages"].append({
                    "page_num": i + 1,
                    "text": text,
                })
                result["text"] += f"\n--- Page {i+1} ---\n{text}"

                # Extract images
                images = page.get_images()
                for img_index, img in enumerate(images):
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    if pix.n < 5:
                        img_bytes = pix.tobytes("png")
                        result["images"].append({
                            "page": i + 1,
                            "index": img_index,
                            "data": img_bytes,
                            "width": pix.width,
                            "height": pix.height,
                        })
                    pix = None

            doc.close()

        except Exception as e:
            logger.error(f"PyMuPDF extraction error: {e}")
            result["error"] = str(e)

        return result

    @staticmethod
    def extract_from_bytes(file_bytes: bytes, filename: str) -> Dict:
        """Extract text from uploaded file bytes."""
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        try:
            result = PDFProcessor.extract_text_pdfplumber(tmp_path)
            result["filename"] = filename
            return result
        finally:
            os.unlink(tmp_path)


@tool
def extract_pdf_text(file_path: str) -> str:
    """Extract all text content from a PDF medical document."""
    processor = PDFProcessor()
    result = processor.extract_text_pdfplumber(file_path)
    return result["text"]


@tool
def extract_pdf_tables(file_path: str) -> str:
    """Extract tables from a PDF medical document (lab reports, etc.)."""
    processor = PDFProcessor()
    result = processor.extract_text_pdfplumber(file_path)
    tables_str = ""
    for table in result["tables"]:
        tables_str += f"\nTable on Page {table['page']}:\n"
        for row in table["data"]:
            tables_str += " | ".join(str(cell) for cell in row) + "\n"
    return tables_str if tables_str else "No tables found in the document."