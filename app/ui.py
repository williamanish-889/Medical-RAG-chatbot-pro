import streamlit as st
import logging

logger = logging.getLogger(__name__)

def pdf_uploader():
    """Handle PDF file uploads with validation."""
    uploaded_files = st.file_uploader(
        "Choose one or more PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Upload medical documents for analysis"
    )
    
    if uploaded_files:
        # Validate uploaded files
        valid_files = []
        for file in uploaded_files:
            # Check file size (max 50MB per file)
            if file.size > 50 * 1024 * 1024:
                st.warning(f"⚠️ File '{file.name}' is too large (> 50MB). Skipping...")
            else:
                valid_files.append(file)
        
        if valid_files:
            st.success(f"✅ {len(valid_files)} valid file(s) selected")
            return valid_files
        else:
            st.error("❌ No valid files selected")
            return None
    
    return None