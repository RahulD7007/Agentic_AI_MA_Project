# app/agents/drug_agent.py

from typing import Dict, List
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.utils.medical_prompts import DRUG_AGENT_PROMPT
from loguru import logger


class DrugInteractionAgent:
    """Agent specialized in drug interactions and medication analysis."""

    def __init__(self):
        self.llm = llm_manager.get_llm()

    async def analyze(self, medications: List[str],
                      conditions: List[str] = None,
                      user_query: str = "Check for drug interactions") -> Dict:
        """Check drug interactions and provide medication analysis."""
        logger.info(f"Drug Agent checking: {medications}")

        meds_str = ", ".join(medications)
        conds_str = ", ".join(conditions) if conditions else "Not specified"

        prompt = DRUG_AGENT_PROMPT.format(
            medications=meds_str,
            conditions=conds_str,
            user_question=user_query,
        )

        messages = [
            SystemMessage(content=(
                "You are a clinical pharmacist AI. Provide detailed drug interaction "
                "analysis with severity ratings and clinical recommendations."
            )),
            HumanMessage(content=prompt),
        ]

        response = self.llm.invoke(messages)

        return {
            "analysis": response.content,
            "medications_checked": medications,
            "conditions": conditions,
            "agent": "drug_agent",
            "disclaimer": (
                "⚠️ Always consult a pharmacist or physician before making "
                "medication changes. This AI analysis does not replace professional advice."
            ),
        }


drug_agent = DrugInteractionAgent()