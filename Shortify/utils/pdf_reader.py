import io

def extract_text_from_pdf(pdf_file) -> str:
    """
    Extracts text from a PDF file-like object.
    Supports both 'pypdf' and 'PyPDF2' dynamically.
    Raises ImportError if neither library is installed.
    """
    text = ""
    
    # Try importing pypdf
    try:
        import pypdf
        reader = pypdf.PdfReader(pdf_file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except ImportError:
        pass

    # Try importing PyPDF2 as fallback
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(pdf_file)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except ImportError:
        raise ImportError(
            "Neither 'pypdf' nor 'PyPDF2' is installed. "
            "Please install one of them by running: pip install pypdf"
        )
