# app/ui/dashboard.py

import streamlit as st
import pandas as pd
from app.database.sql_store import medical_db


def render_dashboard():
    """Render the analytics dashboard."""
    st.header("📊 Medical Analysis Dashboard")

    # Recent analyses
    analyses = medical_db.get_recent_analyses(limit=50)

    if analyses:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Analyses", len(analyses))
        with col2:
            pdf_count = sum(1 for a in analyses if a.get("task_type") == "pdf_agent")
            st.metric("PDF Analyses", pdf_count)
        with col3:
            img_count = sum(1 for a in analyses if a.get("task_type") == "image_agent")
            st.metric("Image Analyses", img_count)
        with col4:
            task_count = sum(1 for a in analyses if a.get("task_type") == "task_agent")
            st.metric("Tasks Completed", task_count)

        st.markdown("---")
        st.subheader("📋 Recent Analysis History")

        df = pd.DataFrame(analyses)
        display_cols = ["timestamp", "task_type", "file_name", "user_query", "status"]
        available_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(df[available_cols], use_container_width=True)

    else:
        st.info("No analyses yet. Start by uploading a file or asking a question!")

    # Tasks
    st.markdown("---")
    st.subheader("📋 Tasks")
    tasks = medical_db.get_tasks()
    if tasks:
        for task in tasks:
            with st.expander(f"{'✅' if task['status'] == 'completed' else '🔄'} {task['title']}"):
                st.write(f"**Status:** {task['status']}")
                st.write(f"**Priority:** {task['priority']}")
                st.write(f"**Created:** {task['created_at']}")
                if task.get("result"):
                    st.write(f"**Result:** {task['result'][:500]}...")
    else:
        st.info("No tasks created yet.")