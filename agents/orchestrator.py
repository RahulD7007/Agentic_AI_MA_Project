# app/agents/orchestrator.py

import asyncio
from typing import Dict, Any, Optional
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.agents.pdf_agent import pdf_agent
from app.agents.image_agent import image_agent
from app.agents.lab_report_agent import lab_report_agent
from app.agents.drug_agent import drug_agent
from app.agents.research_agent import research_agent
from app.agents.task_agent import task_agent
from app.database.sql_store import medical_db
from app.utils.medical_prompts import ORCHESTRATOR_SYSTEM_PROMPT
from loguru import logger


class OrchestratorAgent:
    """Main orchestrator that routes tasks to specialized agents."""

    def __init__(self):
        self.llm = llm_manager.get_llm()
        self.agents = {
            "pdf_agent": pdf_agent,
            "image_agent": image_agent,
            "lab_report_agent": lab_report_agent,
            "drug_agent": drug_agent,
            "research_agent": research_agent,
            "task_agent": task_agent,
        }

    def _determine_route(self, user_query: str,
                         file_type: Optional[str] = None,
                         has_file: bool = False) -> Dict:
        """Determine which agent should handle the request."""

        # File-based routing
        if has_file and file_type:
            if file_type in ["pdf"]:
                return {"agent": "pdf_agent", "reason": "PDF document uploaded"}
            elif file_type in ["png", "jpg", "jpeg", "bmp", "tiff"]:
                return {"agent": "image_agent", "reason": "Medical image uploaded"}
            elif file_type in ["dcm"]:
                return {"agent": "image_agent", "reason": "DICOM image uploaded"}

        # Query-based routing using LLM
        routing_prompt = f"""Based on this user request, determine the best agent to handle it.

User Request: {user_query}
Has File: {has_file}
File Type: {file_type or 'None'}

Available agents:
1. pdf_agent - For PDF document analysis
2. image_agent - For medical image analysis
3. lab_report_agent - For lab test result interpretation
4. drug_agent - For drug interaction checking
5. research_agent - For medical research questions
6. task_agent - For general medical tasks

Respond with ONLY the agent name (e.g., "research_agent") and nothing else."""

        messages = [
            SystemMessage(content="You are a routing assistant. Respond with only the agent name."),
            HumanMessage(content=routing_prompt),
        ]

        response = self.llm.invoke(messages)
        agent_name = response.content.strip().lower().replace('"', '').replace("'", "")

        # Validate agent name
        if agent_name not in self.agents:
            # Fallback logic
            query_lower = user_query.lower()
            if any(w in query_lower for w in ["drug", "medication", "medicine", "interaction"]):
                agent_name = "drug_agent"
            elif any(w in query_lower for w in ["lab", "test", "blood", "result", "cbc", "bmp"]):
                agent_name = "lab_report_agent"
            elif any(w in query_lower for w in ["image", "xray", "x-ray", "scan", "mri", "ct"]):
                agent_name = "image_agent"
            elif any(w in query_lower for w in ["pdf", "document", "report", "file"]):
                agent_name = "pdf_agent"
            elif any(w in query_lower for w in ["research", "study", "evidence", "what is", "explain"]):
                agent_name = "research_agent"
            else:
                agent_name = "task_agent"

        return {"agent": agent_name, "reason": f"Routed based on query analysis"}

    async def process_request(self, user_query: str,
                              file_bytes: bytes = None,
                              file_name: str = None,
                              file_type: str = None,
                              session_id: str = "default") -> Dict:
        """Process a user request by routing to the appropriate agent."""

        logger.info(f"Orchestrator processing: {user_query[:100]}...")

        # Save chat message
        medical_db.save_chat_message(session_id, "user", user_query)

        # Determine routing
        has_file = file_bytes is not None
        route = self._determine_route(user_query, file_type, has_file)
        agent_name = route["agent"]

        logger.info(f"Routing to: {agent_name} - {route['reason']}")

        # Execute with appropriate agent
        try:
            result = await self._execute_agent(
                agent_name, user_query, file_bytes, file_name, file_type
            )

            # Save analysis to database
            medical_db.save_analysis(
                task_type=agent_name,
                user_query=user_query,
                agent_used=agent_name,
                result=str(result.get("analysis", result.get("result", ""))),
                file_name=file_name,
                file_type=file_type,
                metadata={"route_reason": route["reason"]},
            )

            # Save assistant response
            response_content = result.get("analysis", result.get("result", ""))
            medical_db.save_chat_message(session_id, "assistant", response_content)

            result["route_info"] = route
            return result

        except Exception as e:
            logger.error(f"Agent execution error: {e}")
            error_result = {
                "error": str(e),
                "agent": agent_name,
                "analysis": f"I encountered an error while processing your request: {str(e)}. Please try again.",
            }
            return error_result

    async def _execute_agent(self, agent_name: str, user_query: str,
                             file_bytes: bytes = None,
                             file_name: str = None,
                             file_type: str = None) -> Dict:
        """Execute the selected agent."""

        if agent_name == "pdf_agent":
            return await pdf_agent.analyze(
                file_bytes=file_bytes,
                filename=file_name or "document.pdf",
                user_query=user_query,
            )

        elif agent_name == "image_agent":
            return await image_agent.analyze(
                image_bytes=file_bytes,
                filename=file_name or "image.png",
                user_query=user_query,
            )

        elif agent_name == "lab_report_agent":
            lab_data = user_query  # Lab data might be in the query
            if file_bytes:
                # Extract text from uploaded file first
                from app.tools.pdf_tools import PDFProcessor
                extraction = PDFProcessor.extract_from_bytes(file_bytes, file_name)
                lab_data = extraction.get("text", user_query)
            return await lab_report_agent.analyze(
                lab_data=lab_data,
                user_query=user_query,
            )

        elif agent_name == "drug_agent":
            # Extract medications from query
            medications = self._extract_medications(user_query)
            return await drug_agent.analyze(
                medications=medications,
                user_query=user_query,
            )

        elif agent_name == "research_agent":
            return await research_agent.analyze(query=user_query)

        elif agent_name == "task_agent":
            return await task_agent.execute(
                task_details=user_query,
                task_type="general",
            )

        else:
            return await task_agent.execute(task_details=user_query)

    def _extract_medications(self, query: str) -> list:
        """Extract medication names from user query."""
        messages = [
            SystemMessage(content="Extract medication names from the text. Return only a comma-separated list of medication names."),
            HumanMessage(content=query),
        ]
        response = self.llm.invoke(messages)
        meds = [m.strip() for m in response.content.split(",") if m.strip()]
        return meds if meds else [query]


orchestrator = OrchestratorAgent()