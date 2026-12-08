from pypdf import PdfReader
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_text_from_pdf(file_path):
    """Extract text from PDF file with error handling."""
    try:
        if isinstance(file_path, str):
            reader = PdfReader(file_path)
        else:
            # Handle file-like objects (from Streamlit file uploader)
            reader = PdfReader(file_path)
        
        text = ""
        total_pages = len(reader.pages)
        
        for page_num, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                else:
                    logger.warning(f"Page {page_num + 1} of {total_pages} yielded no text (may be image-based)")
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                continue
        
        if not text.strip():
            raise ValueError("No text could be extracted from the PDF. The PDF might be image-based or corrupted.")
        
        return text
    except Exception as e:
        raise RuntimeError(f"Failed to extract text from PDF: {str(e)}")