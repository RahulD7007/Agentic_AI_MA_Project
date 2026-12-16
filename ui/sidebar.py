# app/ui/sidebar.py

import streamlit as st
from app.database.sql_store import medical_db


def render_sidebar():
    """Render the sidebar with navigation and controls."""
    st.sidebar.title("🏥 Medical AI")
    st.sidebar.markdown("---")

    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["💬 Chat", "📊 Dashboard", "📋 Task History", "⚙️ Settings"],
        key="nav_radio",
    )

    st.sidebar.markdown("---")

    # Quick Actions
    st.sidebar.markdown("### ⚡ Quick Actions")

    if st.sidebar.button("🔬 Interpret Lab Results", use_container_width=True):
        st.session_state["quick_action"] = "lab_results"

    if st.sidebar.button("💊 Check Drug Interactions", use_container_width=True):
        st.session_state["quick_action"] = "drug_check"

    if st.sidebar.button("📚 Medical Research", use_container_width=True):
        st.session_state["quick_action"] = "research"

    if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.sidebar.markdown("---")

    # Stats
    st.sidebar.markdown("### 📈 Session Stats")
    recent = medical_db.get_recent_analyses(limit=100)
    st.sidebar.metric("Total Analyses", len(recent))

    return page