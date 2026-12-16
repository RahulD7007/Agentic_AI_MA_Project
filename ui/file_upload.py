# app/ui/file_upload.py

import streamlit as st
from app.services.file_processor import file_processor


def render_file_upload():
    """Render file upload component in sidebar."""
    st.sidebar.markdown("### 📁 Upload Medical Files")

    uploaded_file = st.sidebar.file_uploader(
        "Upload PDF, Image, or Medical File",
        type=["pdf", "png", "jpg", "jpeg", "dcm", "csv", "xlsx", "txt"],
        help="Supported: PDF, PNG, JPG, DICOM, CSV, XLSX, TXT",
        key="file_uploader",
    )

    if uploaded_file:
        is_valid, message = file_processor.validate_file(uploaded_file)

        if is_valid:
            st.sidebar.success(f"✅ {uploaded_file.name} ({uploaded_file.size / 1024:.1f} KB)")

            # Store in session
            st.session_state["uploaded_file"] = uploaded_file
            st.session_state["uploaded_file_bytes"] = uploaded_file.getvalue()
            st.session_state["uploaded_file_name"] = uploaded_file.name
            st.session_state["uploaded_file_type"] = file_processor.get_file_type(
                uploaded_file.name
            )

            # Preview
            file_type = st.session_state["uploaded_file_type"]
            if file_type in ["png", "jpg", "jpeg"]:
                st.sidebar.image(uploaded_file, caption=uploaded_file.name, width=250)

        else:
            st.sidebar.error(f"❌ {message}")
            if "uploaded_file" in st.session_state:
                del st.session_state["uploaded_file"]

    return uploaded_file