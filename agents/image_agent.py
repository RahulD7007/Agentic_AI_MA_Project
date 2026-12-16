# app/agents/image_agent.py

import base64
from typing import Dict
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.tools.image_tools import MedicalImageProcessor
from app.utils.medical_prompts import IMAGE_AGENT_PROMPT
from loguru import logger


class ImageAnalysisAgent:
    """Agent specialized in analyzing medical images."""

    def __init__(self):
        self.vision_llm = llm_manager.get_vision_llm()
        self.image_processor = MedicalImageProcessor()

    async def analyze(self, image_bytes: bytes = None,
                      image_path: str = None,
                      filename: str = "image.png",
                      user_query: str = "Analyze this medical image") -> Dict:
        """Analyze a medical image using vision model."""
        logger.info(f"Image Agent analyzing: {filename}")

        try:
            # Get base64 of image
            if image_bytes:
                image_b64 = base64.b64encode(image_bytes).decode("utf-8")
            elif image_path:
                with open(image_path, "rb") as f:
                    image_b64 = base64.b64encode(f.read()).decode("utf-8")
            else:
                return {"error": "No image provided"}

            # Determine image type
            if filename.lower().endswith(".dcm"):
                dicom_data = self.image_processor.analyze_dicom(image_path)
                if "error" in dicom_data:
                    return dicom_data
                image_b64 = dicom_data["base64"]
                extra_context = f"\nDICOM Metadata - Modality: {dicom_data.get('modality')}, Body Part: {dicom_data.get('body_part')}"
            else:
                extra_context = ""

            # Analyze with Vision LLM
            prompt_text = IMAGE_AGENT_PROMPT.format(
                user_question=user_query + extra_context
            )

            messages = [
                HumanMessage(content=[
                    {"type": "text", "text": prompt_text},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_b64}",
                            "detail": "high"
                        }
                    },
                ])
            ]

            response = self.vision_llm.invoke(messages)

            result = {
                "analysis": response.content,
                "filename": filename,
                "agent": "image_agent",
                "disclaimer": (
                    "⚠️ DISCLAIMER: This AI analysis is for informational purposes only. "
                    "It is NOT a medical diagnosis. Please consult a qualified healthcare "
                    "professional for proper medical evaluation and diagnosis."
                ),
            }

            return result

        except Exception as e:
            logger.error(f"Image analysis error: {e}")
            return {"error": str(e)}


image_agent = ImageAnalysisAgent()