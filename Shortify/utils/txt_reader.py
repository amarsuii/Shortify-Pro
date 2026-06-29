def extract_text_from_txt(txt_file):
    """
    Extract text from uploaded TXT file.
    """
    try:
        txt_file.seek(0)
        return txt_file.read().decode("utf-8")
    except UnicodeDecodeError:
        txt_file.seek(0)
        return txt_file.read().decode("latin-1")