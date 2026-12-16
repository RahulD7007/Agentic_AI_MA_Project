# app/agents/pdf_agent.py

from typing import Dict, Any
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.tools.pdf_tools import PDFProcessor
from app.tools.ocr_tools import MedicalOCR
from app.database.vector_store import medical_vector_store
from app.utils.medical_prompts import PDF_AGENT_PROMPT
from loguru import logger


class PDFAnalysisAgent:
    """Agent specialized in analyzing medical PDF documents."""

    def __init__(self):
        self.llm = llm_manager.get_llm()
        self.pdf_processor = PDFProcessor()
        self.ocr = MedicalOCR()

    async def analyze(self, file_path: str = None,
                      file_bytes: bytes = None,
                      filename: str = "document.pdf",
                      user_query: str = "Analyze this medical document") -> Dict:
        """Analyze a medical PDF document."""
        logger.info(f"PDF Agent analyzing: {filename}")

        # Step 1: Extract text
        if file_bytes:
            extraction = self.pdf_processor.extract_from_bytes(file_bytes, filename)
        elif file_path:
            extraction = self.pdf_processor.extract_text_pdfplumber(file_path)
        else:
            return {"error": "No file provided"}

        text_content = extraction.get("text", "")
        tables = extraction.get("tables", [])

        # Step 2: If text is minimal, try OCR
        if len(text_content.strip()) < 50:
            logger.info("Low text content, attempting OCR...")
            if file_path:
                ocr_result = self.ocr.extract_text_easyocr(file_path)
                if "full_text" in ocr_result:
                    text_content = ocr_result["full_text"]

        # Step 3: Store in vector database for future reference
        medical_vector_store.add_document(
            text=text_content,
            metadata={
                "type": "uploaded_document",
                "filename": filename,
                "source": "pdf_agent",
            }
        )

        # Step 4: Analyze with LLM
        prompt = PDF_AGENT_PROMPT.format(
            document_content=text_content[:8000],  # Limit for context window
            user_question=user_query,
        )

        messages = [
            SystemMessage(content="You are an expert medical document analyst."),
            HumanMessage(content=prompt),
        ]

        response = self.llm.invoke(messages)

        # Step 5: Format tables if present
        tables_summary = ""
        if tables:
            tables_summary = "\n\n📊 **Extracted Tables:**\n"
            for t in tables[:5]:  # Limit tables
                tables_summary += f"\nTable (Page {t['page']}):\n"
                for row in t["data"][:20]:  # Limit rows
                    tables_summary += " | ".join(str(c) for c in row if c) + "\n"

        result = {
            "analysis": response.content,
            "tables": tables_summary,
            "metadata": extraction.get("metadata", {}),
            "text_length": len(text_content),
            "num_pages": extraction.get("metadata", {}).get("num_pages", 0),
            "agent": "pdf_agent",
        }

        return result


pdf_agent = PDFAnalysisAgent()