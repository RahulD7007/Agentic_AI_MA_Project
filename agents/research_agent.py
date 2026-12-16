# app/agents/research_agent.py

from typing import Dict
from langchain.schema import HumanMessage, SystemMessage
from app.models.llm_manager import llm_manager
from app.database.vector_store import medical_vector_store
from app.utils.medical_prompts import RESEARCH_AGENT_PROMPT
from loguru import logger


class ResearchAgent:
    """Agent for medical research and knowledge retrieval (RAG)."""

    def __init__(self):
        self.llm = llm_manager.get_llm()

    async def analyze(self, query: str) -> Dict:
        """Search medical knowledge base and provide evidence-based answers."""
        logger.info(f"Research Agent querying: {query}")

        # RAG: Retrieve relevant documents
        relevant_docs = medical_vector_store.search(query, k=5)
        context = "\n\n".join([
            f"Source: {doc.metadata.get('source', 'Unknown')}\n{doc.page_content}"
            for doc in relevant_docs
        ])

        if not context.strip():
            context = "No specific documents found in knowledge base. Using general medical knowledge."

        prompt = RESEARCH_AGENT_PROMPT.format(
            context=context,
            user_question=query,
        )

        messages = [
            SystemMessage(content=(
                "You are a medical research assistant. Provide evidence-based "
                "information with appropriate caveats and references."
            )),
            HumanMessage(content=prompt),
        ]

        response = self.llm.invoke(messages)

        return {
            "analysis": response.content,
            "sources": [doc.metadata for doc in relevant_docs],
            "agent": "research_agent",
        }


research_agent = ResearchAgent()