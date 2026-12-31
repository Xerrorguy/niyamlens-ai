
import streamlit as st
from core.pdf_processor import extract_pdf_text

st.set_page_config(
    page_title="NiyamLens AI",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 NiyamLens")
st.subheader("From Documents to Decisions")

st.caption(
    "AI-powered Document Intelligence & Decision Engine"
)

st.divider()

with st.sidebar:
    st.title("NiyamLens AI")
    st.caption("Secret Santa Hackathon 2026")

    st.header("Workspace")
    st.write("📄 Document Intelligence")
    st.write("🧠 Rule Extraction — Coming Soon")
    st.write("⚡ Decision Simulator — Coming Soon")
    st.write("🌐 Evidence Graph — Coming Soon")

uploaded_file = st.file_uploader(
    "Upload your PDF document",
    type=["pdf"]
)

if uploaded_file is not None:

    try:
        with st.spinner("Analysing your document..."):
            pages = extract_pdf_text(
                uploaded_file.getvalue()
            )

        total_words = sum(
            len(page["text"].split())
            for page in pages
        )

        st.success("Document processed successfully!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Pages", len(pages))
        col2.metric("Total Words", total_words)
        col3.metric("Status", "Processed")

        if total_words == 0:
            st.warning(
                "No readable text found. "
                "This document may require OCR."
            )

        st.divider()
        st.subheader("Document Intelligence Preview")

        for page in pages:
            with st.expander(f"Page {page['page']}"):
                st.write(
                    page["text"] or "No text detected."
                )

    except Exception as error:
        st.error(f"Unable to process PDF: {error}")

else:
    st.info("Upload a PDF to begin your analysis.")
