# app/ui/chat_interface.py

import streamlit as st
import asyncio
from typing import Optional


def render_chat_message(role: str, content: str, agent: str = None):
    """Render a chat message with styling."""
    if role == "user":
        with st.chat_message("user", avatar="👤"):
            st.markdown(content)
    else:
        with st.chat_message("assistant", avatar="🏥"):
            if agent:
                st.caption(f"🤖 Agent: {agent}")
            st.markdown(content)


def render_chat_interface():
    """Render the main chat interface."""
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": """👋 **Welcome to the Medical AI Assistant!**

I can help you with:
- 📄 **Analyze medical PDFs** (reports, prescriptions, discharge summaries)
- 🖼️ **Analyze medical images** (X-rays, skin lesions, scanned documents)
- 🔬 **Interpret lab results** (blood work, urinalysis, etc.)
- 💊 **Check drug interactions** (multiple medications)
- 📚 **Medical research** (conditions, treatments, guidelines)
- ✅ **Execute medical tasks** (summaries, comparisons, scheduling)

Upload a file or type your question to get started!""",
            "agent": "system",
        })

    # Display chat history
    for msg in st.session_state.messages:
        render_chat_message(
            msg["role"],
            msg["content"],
            msg.get("agent"),
        )