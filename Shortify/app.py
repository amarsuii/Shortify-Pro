import streamlit as st
from pathlib import Path
from extractive_summarizer import generate_summary

from utils.pdf_reader import extract_text_from_pdf
from utils.doc_reader import extract_text_from_docx
from utils.txt_reader import extract_text_from_txt
from ai_summarizer import ai_generate_summary

import time

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="SHORTIFY PRO",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# INITIALIZE SESSION STATE
# -----------------------------
if "history" not in st.session_state:
    st.session_state.history = []
if "enable_ai" not in st.session_state:
    st.session_state.enable_ai = True
if "dark_theme" not in st.session_state:
    st.session_state.dark_theme = True
if "auto_download" not in st.session_state:
    st.session_state.auto_download = False

# -----------------------------
# AUTO-RENAME LOGO FILE IF REQUIRED
# -----------------------------
logo_bad = Path("assets/logo.png'")
logo_good = Path("assets/logo.png")
if logo_bad.exists():
    try:
        if logo_good.exists():
            logo_bad.unlink()
        else:
            logo_bad.rename(logo_good)
    except Exception:
        pass

# Copy the generated logo if the current one is empty or missing
temp_logo = Path(r"C:\Users\Amarnath\.gemini\antigravity-ide\brain\3a983d36-aed3-40db-9140-f4d7d7f52f8c\shortify_logo_1782731438139.png")
if temp_logo.exists():
    try:
        if not logo_good.exists() or logo_good.stat().st_size == 0:
            import shutil
            logo_good.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(temp_logo, logo_good)
    except Exception:
        pass

# -----------------------------
# LOAD CSS
# -----------------------------
css_file = Path("assets/style.css")
if css_file.exists():
    try:
        with open(css_file, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except Exception:
        pass

# -----------------------------
# SIDEBAR
# -----------------------------
with st.sidebar:
    if logo_good.exists() and logo_good.stat().st_size > 0:
        try:
            st.image(str(logo_good), width=120)
        except Exception:
            pass

    st.title("SHORTIFY PRO")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📄 Summarizer",
            "📊 Analytics",
            "⚙ Settings",
            "ℹ About"
        ]
    )

    st.markdown("---")

    # Filter methods depending on settings
    ai_enabled = st.session_state.get("enable_ai", True)
    methods = ["Extractive NLP"]
    if ai_enabled:
        methods.extend(["AI (BART)", "Compare Both"])

    summary_method = st.selectbox(
        "Summary Method",
        options=methods,
        index=0
    )

    summary_length = st.select_slider(
        "Summary Length",
        options=["Short", "Medium", "Long"],
        value="Medium"
    )

    st.markdown("---")

    st.info(
        """
SHORTIFY PRO

Version 2.0

AI Document Intelligence Platform
"""
    )

# -----------------------------
# DASHBOARD
# -----------------------------
if page == "🏠 Dashboard":
    st.markdown(
        """
        <h1 style='text-align:center'>
        📄 SHORTIFY PRO
        </h1>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <h4 style='text-align:center;color:gray'>
        AI Powered Document Summarization Platform
        </h4>
        """,
        unsafe_allow_html=True
    )

    st.write("")

    # Calculate statistics from session history
    history = st.session_state.history
    total_docs = len(history)
    total_words_saved = sum(item["words_saved"] for item in history)
    avg_compression = sum(item["compression"] for item in history) / total_docs if total_docs > 0 else 0.0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Documents Summarized",
            f"{total_docs}"
        )

    with col2:
        st.metric(
            "Total Runs",
            f"{total_docs}"
        )

    with col3:
        st.metric(
            "Words Saved",
            f"{total_words_saved:,}"
        )

    with col4:
        st.metric(
            "Avg. Compression",
            f"{avg_compression:.1f}%"
        )

    st.divider()

    st.subheader("🕰 Recent History")
    if history:
        # Dependency-free markdown table rendering
        table_rows = []
        for item in reversed(history[-5:]): # Show last 5
            table_rows.append(
                f"| {item['timestamp']} | {item['filename']} | {item['method']} | {item['original_words']} | {item['summary_words']} | {item['compression']:.1f}% |"
            )
        
        st.markdown(
            "| Time | Document | Method | Orig. Words | Summ. Words | Compression |\n"
            "| --- | --- | --- | --- | --- | --- |\n" +
            "\n".join(table_rows)
        )
    else:
        st.info("No documents summarized yet. Head over to the 📄 Summarizer page to get started!")

# -----------------------------
# SUMMARIZER
# -----------------------------
elif page == "📄 Summarizer":
    st.markdown("<h1 style='text-align:center'>📄 Document Summarizer</h1>", unsafe_allow_html=True)
    st.write("")

    st.subheader("📂 Upload Document")
    uploaded_file = st.file_uploader(
        "Upload PDF, DOCX or TXT",
        type=["pdf", "docx", "txt"]
    )

    st.divider()

    st.subheader("📝 Paste Text")
    user_text = st.text_area(
        "",
        height=300,
        placeholder="Paste your article, document or paragraph here...",
        key="pasted_text"
    )

    st.write("")

    c1, c2 = st.columns([2, 1])

    with c1:
        summarize_btn = st.button(
            "🚀 Generate Summary",
            use_container_width=True
        )

    with c2:
        clear_btn = st.button(
            "🗑 Clear",
            use_container_width=True
        )

    if clear_btn:
        st.session_state.pasted_text = ""
        st.rerun()

    st.divider()

    if summarize_btn:
        start_time = time.time()
        document_text = ""
        filename = "Pasted Text"

        if uploaded_file is not None:
            filename = uploaded_file.name
            if uploaded_file.name.endswith(".pdf"):
                document_text = extract_text_from_pdf(uploaded_file)
            elif uploaded_file.name.endswith(".docx"):
                document_text = extract_text_from_docx(uploaded_file)
            elif uploaded_file.name.endswith(".txt"):
                document_text = extract_text_from_txt(uploaded_file)
        else:
            document_text = user_text

        if len(document_text.strip()) == 0:
            st.warning("Please upload a file or paste some text.")
        else:
            with st.spinner("Generating summary..."):
                summary_extractive = ""
                summary_ai = ""
                
                # Check settings
                ai_enabled = st.session_state.get("enable_ai", True)
                actual_method = summary_method
                if not ai_enabled and actual_method in ["AI (BART)", "Compare Both"]:
                    st.warning("AI features are disabled in Settings. Falling back to Extractive NLP.")
                    actual_method = "Extractive NLP"

                # Generate Extractive summary if selected
                if actual_method in ["Extractive NLP", "Compare Both"]:
                    if summary_length == "Short":
                        result = generate_summary(document_text, percentage=0.20)
                    elif summary_length == "Medium":
                        result = generate_summary(document_text, percentage=0.40)
                    else:
                        result = generate_summary(document_text, percentage=0.60)

                    summary_extractive = result["summary"]
                    ext_orig_words = len(document_text.split())
                    ext_summ_words = len(summary_extractive.split())
                    ext_compression = result["compression_ratio"]

                # Generate AI summary if selected
                if actual_method in ["AI (BART)", "Compare Both"]:
                    try:
                        summary_ai = ai_generate_summary(
                            document_text,
                            summary_length
                        )
                    except Exception as e:
                        st.error(f"Error during AI Summarization: {e}")
                        summary_ai = f"Error: {e}"

                    ai_orig_words = len(document_text.split())
                    ai_summ_words = len(summary_ai.split()) if not summary_ai.startswith("Error") else 0
                    if ai_orig_words > 0 and ai_summ_words > 0:
                        ai_compression = round(
                            (1 - (ai_summ_words / ai_orig_words)) * 100,
                            1
                        )
                    else:
                        ai_compression = 0.0

            processing_time = round(time.time() - start_time, 2)
            orig_words = len(document_text.split())

            # Save statistics and metrics
            if actual_method == "AI (BART)":
                summ_words = ai_summ_words
                comp = ai_compression
                words_saved = max(0, orig_words - ai_summ_words)
            elif actual_method == "Extractive NLP":
                summ_words = ext_summ_words
                comp = ext_compression
                words_saved = max(0, orig_words - ext_summ_words)
            else: # Compare Both
                summ_words = ai_summ_words
                comp = round((ext_compression + ai_compression) / 2, 1)
                words_saved = max(0, orig_words - min(ext_summ_words, ai_summ_words))

            history_item = {
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "filename": filename,
                "method": actual_method,
                "original_words": orig_words,
                "summary_words": summ_words,
                "compression": comp,
                "processing_time": processing_time,
                "words_saved": words_saved
            }
            st.session_state.history.append(history_item)

            st.success("Summary Generated Successfully!")
            st.divider()

            # Display original document in expander
            with st.expander("📄 View Original Document"):
                st.write(document_text)

            st.divider()

            # Display generated summaries
            if actual_method == "Compare Both":
                col_ext, col_ai = st.columns(2)
                with col_ext:
                    st.markdown("### 📝 Extractive NLP Summary")
                    st.info(summary_extractive)
                    
                    st.markdown("#### Metrics")
                    e1, e2, e3 = st.columns(3)
                    e1.metric("Summary Words", f"{ext_summ_words}")
                    e2.metric("Compression", f"{ext_compression}%")
                    e3.metric("Words Saved", f"{ext_orig_words - ext_summ_words}")
                    
                    st.download_button(
                        "📥 Download Extractive Summary",
                        summary_extractive,
                        file_name=f"extractive_summary_{filename}.txt",
                        key="dl_ext"
                    )

                with col_ai:
                    st.markdown("### 🤖 AI (BART) Summary")
                    if summary_ai.startswith("Error:"):
                        st.error(summary_ai)
                    else:
                        st.success(summary_ai)
                        
                        st.markdown("#### Metrics")
                        a1, a2, a3 = st.columns(3)
                        a1.metric("Summary Words", f"{ai_summ_words}")
                        a2.metric("Compression", f"{ai_compression}%")
                        a3.metric("Words Saved", f"{ai_orig_words - ai_summ_words}")
                        
                        st.download_button(
                            "📥 Download AI Summary",
                            summary_ai,
                            file_name=f"ai_summary_{filename}.txt",
                            key="dl_ai"
                        )
            else:
                st.subheader("📝 Generated Summary")
                summary_text = summary_extractive if actual_method == "Extractive NLP" else summary_ai
                
                if actual_method == "AI (BART)":
                    st.success(summary_text)
                else:
                    st.info(summary_text)

                st.divider()

                # Overall metrics
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Original Words", orig_words)
                c2.metric("Summary Words", summ_words)
                c3.metric("Compression", f"{comp}%")
                c4.metric("Processing Time", f"{processing_time}s")

                st.download_button(
                    "📥 Download Summary",
                    summary_text,
                    file_name=f"summary_{filename}.txt"
                )

# -----------------------------
# ANALYTICS
# -----------------------------
elif page == "📊 Analytics":
    st.title("📊 Analytics Dashboard")

    history = st.session_state.get("history", [])
    if not history:
        st.info("No data available yet. Generate summaries to populate the analytics dashboard!")
    else:
        st.write("Explore your summarization history and model comparison metrics.")

        try:
            import plotly.express as px
            import pandas as pd

            df = pd.DataFrame(history)

            # Chart 1: Compression ratio over time
            st.subheader("📈 Compression Ratio by Document")
            fig1 = px.line(
                df,
                x="timestamp",
                y="compression",
                color="method",
                title="Compression Ratio (%) over Time",
                labels={"timestamp": "Time", "compression": "Compression Ratio (%)", "method": "Method"},
                markers=True
            )
            fig1.update_layout(template="plotly_dark")
            st.plotly_chart(fig1, use_container_width=True)

            col_c1, col_c2 = st.columns(2)

            with col_c1:
                # Chart 2: Words saved per run
                st.subheader("📊 Words Saved by Run")
                fig2 = px.bar(
                    df,
                    x="timestamp",
                    y="words_saved",
                    color="method",
                    title="Words Saved per Summary",
                    labels={"timestamp": "Time", "words_saved": "Words Saved", "method": "Method"}
                )
                fig2.update_layout(template="plotly_dark")
                st.plotly_chart(fig2, use_container_width=True)

            with col_c2:
                # Chart 3: Processing time comparison
                st.subheader("⏱ Processing Time Comparison")
                fig3 = px.bar(
                    df,
                    x="method",
                    y="processing_time",
                    title="Processing Time by Method",
                    labels={"method": "Method", "processing_time": "Processing Time (seconds)"},
                    color="method"
                )
                fig3.update_layout(template="plotly_dark")
                st.plotly_chart(fig3, use_container_width=True)

        except ImportError as e:
            st.error(f"Required libraries for Analytics are missing: {e}. Please ensure 'plotly' and 'pandas' are installed.")

# -----------------------------
# SETTINGS
# -----------------------------
elif page == "⚙ Settings":
    st.title("⚙ Settings")

    st.session_state.dark_theme = st.checkbox("Dark Theme", value=st.session_state.dark_theme)
    st.session_state.enable_ai = st.checkbox("Enable AI (BART)", value=st.session_state.enable_ai)
    st.session_state.auto_download = st.checkbox("Download Summary Automatically", value=st.session_state.auto_download)

    st.success("Settings updated successfully!")

# -----------------------------
# ABOUT
# -----------------------------
elif page == "ℹ About":
    st.title("About SHORTIFY PRO")

    st.write(
        """
SHORTIFY PRO is an AI-powered NLP application that summarizes long
documents using both traditional extractive NLP and Transformer-based AI models.

Features:

• Extractive NLP

• AI (BART)

• PDF Support

• DOCX Support

• TXT Support

• Analytics Dashboard

• Download Summary

Developed using:
- Python
- Streamlit
- Transformers
- PyTorch
"""
    )

st.markdown("---")
st.caption("© 2026 SHORTIFY PRO | Developed by Amarnath Jayesh")