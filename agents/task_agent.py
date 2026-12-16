# app/agents/task_agent.py

from typing import Dict, Any
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.utils.medical_prompts import TASK_AGENT_PROMPT
from loguru import logger


class TaskExecutionAgent:
    """Agent for executing general medical tasks."""

    def __init__(self):
        self.llm = llm_manager.get_llm()

    async def execute(self, task_details: str,
                      available_data: str = "",
                      task_type: str = "general") -> Dict:
        """Execute a medical task."""
        logger.info(f"Task Agent executing: {task_type}")

        prompt = TASK_AGENT_PROMPT.format(
            task_details=task_details,
            available_data=available_data,
        )

        messages = [
            SystemMessage(content=(
                "You are a medical task execution assistant. "
                "Complete tasks thoroughly and accurately."
            )),
            HumanMessage(content=prompt),
        ]

        response = self.llm.invoke(messages)

        return {
            "result": response.content,
            "task_type": task_type,
            "agent": "task_agent",
        }


task_agent = TaskExecutionAgent()