import streamlit as st
from transformers import pipeline

@st.cache_resource
def load_model():
    """
    Load the BART summarization model only once.
    """
    return pipeline(
        "summarization",
        model="facebook/bart-large-cnn"
    )


def ai_generate_summary(text, length="Medium"):
    """
    Generate an AI summary using BART.
    """

    summarizer = load_model()

    if len(text.split()) < 30:
        return text

    if length == "Short":
        max_length = 80
        min_length = 30

    elif length == "Long":
        max_length = 220
        min_length = 80

    else:
        max_length = 140
        min_length = 50

    summary = summarizer(
        text,
        max_length=max_length,
        min_length=min_length,
        do_sample=False
    )

    return summary[0]["summary_text"]