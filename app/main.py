# app/main.py

import streamlit as st
import asyncio
import sys
import uuid
from pathlib import Path

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.agents.orchestrator import orchestrator
from app.ui.chat_interface import render_chat_interface, render_chat_message
from app.ui.file_upload import render_file_upload
from app.ui.sidebar import render_sidebar
from app.ui.dashboard import render_dashboard
from app.database.sql_store import medical_db
from app.config import settings
from loguru import logger

# Configure logging
logger.add(str(settings.LOG_DIR / "app.log"), rotation="10 MB")

# Page config
st.set_page_config(
    page_title="Medical AI Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
<style>
    .stApp {
        max-width: 1200px;
        margin: 0 auto;
    }
    .medical-disclaimer {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
        font-size: 0.85em;
    }
    .agent-badge {
        background-color: #e3f2fd;
        border-radius: 15px;
        padding: 2px 10px;
        font-size: 0.8em;
        color: #1565c0;
    }
    .critical-alert {
        background-color: #ffebee;
        border-left: 4px solid #f44336;
        padding: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


def get_session_id():
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    return st.session_state.session_id


async def process_user_input(user_query: str, uploaded_file=None):
    """Process user input with the orchestrator."""

    file_bytes = None
    file_name = None
    file_type = None

    if "uploaded_file_bytes" in st.session_state and st.session_state.get("uploaded_file_bytes"):
        file_bytes = st.session_state["uploaded_file_bytes"]
        file_name = st.session_state.get("uploaded_file_name")
        file_type = st.session_state.get("uploaded_file_type")

    result = await orchestrator.process_request(
        user_query=user_query,
        file_bytes=file_bytes,
        file_name=file_name,
        file_type=file_type,
        session_id=get_session_id(),
    )

    return result


def main():
    """Main application entry point."""

    # Sidebar
    page = render_sidebar()
    uploaded_file = render_file_upload()

    if page == "💬 Chat":
        # Header
        st.title("🏥 Medical AI Assistant")
        st.caption("Powered by Agentic AI | Upload files or ask medical questions")

        # Disclaimer
        st.markdown("""
        <div class="medical-disclaimer">
            ⚠️ <strong>Medical Disclaimer:</strong> This AI assistant is for informational
            purposes only and does not provide medical diagnoses. Always consult qualified
            healthcare professionals for medical decisions.
        </div>
        """, unsafe_allow_html=True)

        # Chat interface
        render_chat_interface()

        # Handle quick actions
        if "quick_action" in st.session_state:
            action = st.session_state.pop("quick_action")
            if action == "lab_results":
                st.session_state["prefill"] = "Please interpret these lab results: "
            elif action == "drug_check":
                st.session_state["prefill"] = "Check interactions between these medications: "
            elif action == "research":
                st.session_state["prefill"] = "Research this medical topic: "

        # Chat input
        prefill = st.session_state.pop("prefill", "")
        user_input = st.chat_input(
            "Ask a medical question or describe what to analyze...",
            key="chat_input",
        )

        if user_input:
            # Add user message
            st.session_state.messages.append({
                "role": "user",
                "content": user_input,
            })
            render_chat_message("user", user_input)

            # Process with orchestrator
            with st.spinner("🔄 Analyzing... (routing to specialized agent)"):
                try:
                    result = asyncio.run(process_user_input(user_input))

                    # Build response
                    agent_name = result.get("agent", result.get("route_info", {}).get("agent", "assistant"))
                    analysis = result.get("analysis", result.get("result", ""))
                    tables = result.get("tables", "")
                    disclaimer = result.get("disclaimer", "")

                    full_response = analysis
                    if tables:
                        full_response += f"\n\n{tables}"
                    if disclaimer:
                        full_response += f"\n\n---\n{disclaimer}"

                    # Add assistant message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": full_response,
                        "agent": agent_name,
                    })

                    render_chat_message("assistant", full_response, agent_name)

                    # Clear uploaded file after processing
                    if "uploaded_file_bytes" in st.session_state:
                        del st.session_state["uploaded_file_bytes"]

                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    logger.opt(exception=True).error("Processing error: {}", e)

    elif page == "📊 Dashboard":
        render_dashboard()

    elif page == "📋 Task History":
        st.header("📋 Analysis History")
        analyses = medical_db.get_recent_analyses(limit=50)
        for analysis in analyses:
            with st.expander(
                f"🔬 {analysis.get('task_type', 'N/A')} - {analysis.get('timestamp', '')[:19]}"
            ):
                st.write(f"**Query:** {analysis.get('user_query', 'N/A')}")
                st.write(f"**File:** {analysis.get('file_name', 'N/A')}")
                st.write(f"**Agent:** {analysis.get('agent_used', 'N/A')}")
                st.markdown("**Result:**")
                st.markdown(analysis.get("result", "No result")[:2000])

    elif page == "⚙️ Settings":
        st.header("⚙️ Settings")

        st.subheader("🤖 Model Settings")
        model = st.selectbox("LLM Model", ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"])
        temp = st.slider("Temperature", 0.0, 1.0, 0.1)

        st.subheader("📁 Knowledge Base")
        if st.button("📥 Index Knowledge Base"):
            with st.spinner("Indexing medical knowledge..."):
                from app.database.vector_store import medical_vector_store
                medical_vector_store.add_medical_knowledge(
                    str(settings.KNOWLEDGE_BASE_DIR)
                )
                st.success("✅ Knowledge base indexed!")

        st.subheader("🗃️ Database")
        if st.button("🧹 Clean Old Files"):
            from app.services.file_processor import file_processor
            file_processor.cleanup_old_files()
            st.success("✅ Old files cleaned!")


if __name__ == "__main__":
    main()