def extract_text_from_docx(docx_file) -> str:
    """
    Extracts text from a DOCX file-like object.
    Requires 'python-docx' (imported as 'docx').
    Raises ImportError if python-docx is not installed.
    """
    try:
        import docx
        doc = docx.Document(docx_file)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    full_text.append(cell.text)
        return "\n".join(full_text)
    except ImportError:
        raise ImportError(
            "The 'python-docx' library is not installed. "
            "Please install it by running: pip install python-docx"
        )
