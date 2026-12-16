# app/agents/lab_report_agent.py

from typing import Dict
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.utils.medical_prompts import LAB_REPORT_PROMPT
from loguru import logger


class LabReportAgent:
    """Agent specialized in interpreting laboratory results."""

    def __init__(self):
        self.llm = llm_manager.get_llm()

    async def analyze(self, lab_data: str,
                      user_query: str = "Interpret these lab results") -> Dict:
        """Analyze laboratory test results."""
        logger.info("Lab Report Agent analyzing results")

        prompt = LAB_REPORT_PROMPT.format(
            lab_data=lab_data,
            user_question=user_query,
        )

        messages = [
            SystemMessage(content=(
                "You are an expert clinical laboratory scientist. "
                "Provide thorough analysis of lab results with clinical context."
            )),
            HumanMessage(content=prompt),
        ]

        response = self.llm.invoke(messages)

        return {
            "analysis": response.content,
            "agent": "lab_report_agent",
            "disclaimer": (
                "⚠️ Lab result interpretation is for informational purposes only. "
                "Consult your healthcare provider for clinical decisions."
            ),
        }


lab_report_agent = LabReportAgent()