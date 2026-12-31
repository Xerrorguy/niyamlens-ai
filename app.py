
import hashlib
from collections import Counter

import streamlit as st

from core.pdf_processor import extract_pdf_text
from core.rule_extractor import extract_rules


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NiyamLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM UI
# ==========================================

st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stMetric"] {
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(129, 140, 248, 0.25);
    padding: 18px;
    border-radius: 14px;
}

.stButton > button {
    border-radius: 10px;
    font-weight: 600;
    min-height: 45px;
}

.hero {
    padding: 28px;
    border-radius: 18px;
    background: linear-gradient(
        120deg, #111827, #312e81
    );
    border: 1px solid #6366f1;
    margin-bottom: 24px;
    color: white;
}

.hero h1 {
    color: white;
    margin: 0;
    font-size: 42px;
}

.hero p {
    color: #c7d2fe;
    margin-bottom: 0;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# SESSION STATE
# ==========================================

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "document_id" not in st.session_state:
    st.session_state.document_id = None

if "pages" not in st.session_state:
    st.session_state.pages = []


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🔍 NiyamLens AI")

    st.caption("From Documents to Decisions")

    st.divider()

    st.subheader("Workspace")

    st.write("📄 Document Intelligence")
    st.write("🧠 AI Rule Extraction")
    st.write("🛡️ Evidence Verification")
    st.write("📊 Rule Analytics")

    st.divider()

    st.subheader("Upcoming Modules")

    st.caption("⚡ What-if Decision Simulator")
    st.caption("🌐 Interactive Evidence Graph")

    st.divider()

    st.caption("Secret Santa Hackathon 2026")
    st.caption("Version 0.2 | Intelligence Engine")

    if st.button(
        "Reset Analysis",
        use_container_width=True
    ):
        st.session_state.analysis = None
        st.rerun()


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <h1>NiyamLens AI</h1>
    <h3>From Documents to Decisions</h3>
    <p>
        Transform complex documents into structured,
        explainable and evidence-grounded intelligence.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# DOCUMENT UPLOAD
# ==========================================

st.subheader("📂 Document Workspace")

uploaded_file = st.file_uploader(
    "Upload a policy, rulebook or guideline",
    type=["pdf"]
)

st.caption(
    "Use public, text-based PDF documents. "
    "AI analysis sends extracted text to Gemini."
)

if uploaded_file is None:

    st.session_state.analysis = None
    st.session_state.document_id = None
    st.session_state.pages = []

    st.info(
        "Upload a PDF to begin your "
        "document intelligence journey."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📄 Understand")
        st.write(
            "Extract information from "
            "complex documents."
        )

    with col2:
        st.subheader("🧠 Analyse")
        st.write(
            "Identify rules, conditions, "
            "deadlines and exceptions."
        )

    with col3:
        st.subheader("🛡️ Verify")
        st.write(
            "Trace extracted rules back "
            "to original source evidence."
        )

    st.stop()


# ==========================================
# PDF PROCESSING
# ==========================================

file_bytes = uploaded_file.getvalue()

document_id = hashlib.sha256(
    file_bytes
).hexdigest()

if document_id != st.session_state.document_id:

    st.session_state.analysis = None
    st.session_state.pages = []
    st.session_state.document_id = None

    try:

        with st.spinner("Processing document..."):

            st.session_state.pages = (
                extract_pdf_text(file_bytes)
            )

        st.session_state.document_id = document_id

    except Exception:

        st.error("Unable to read this PDF document.")
        st.stop()


pages = st.session_state.pages

total_words = sum(
    len(page["text"].split())
    for page in pages
)

if total_words == 0:

    st.warning(
        "No readable text found. "
        "Scanned PDFs require OCR."
    )

    st.stop()


st.success("Document processed successfully!")

col1, col2, col3 = st.columns(3)

col1.metric("Total Pages", len(pages))
col2.metric("Total Words", f"{total_words:,}")
col3.metric("Document Status", "Ready")


# ==========================================
# AI ANALYSIS BUTTON
# ==========================================

st.divider()

if st.button(
    "🧠 Analyse Document with AI",
    type="primary",
    use_container_width=True
):

    st.session_state.analysis = None

    try:

        with st.spinner(
            "Extracting rules and matching "
            "source evidence..."
        ):

            st.session_state.analysis = (
                extract_rules(pages)
            )

        st.success("AI analysis completed!")

    except Exception as error:

        st.error(
            "AI analysis failed. Check your "
            "API configuration, model and quota."
        )

        st.caption(
            f"Error type: {type(error).__name__}"
        )


analysis = st.session_state.analysis


# ==========================================
# INTELLIGENCE DASHBOARD
# ==========================================

if analysis is not None:

    rules = analysis.rules

    st.divider()

    st.header("📊 Intelligence Dashboard")

    category_counts = Counter(
        rule.category for rule in rules
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Extracted Rules", len(rules))

    c2.metric(
        "Eligibility Rules",
        category_counts.get("Eligibility", 0)
    )

    c3.metric(
        "Restrictions",
        category_counts.get("Restriction", 0)
    )

    c4.metric(
        "Evidence Matched",
        len(rules)
    )

    st.caption(
        "Evidence matching confirms that quotations "
        "appear in the source page. It does not "
        "guarantee correct AI interpretation."
    )

    if not rules:
        st.warning(
            "No rules with matching source evidence "
            "were returned."
        )

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Overview",
        "🧠 Extracted Rules",
        "🛡️ Evidence",
        "📥 Export"
    ])


    # ======================================
    # TAB 1: OVERVIEW
    # ======================================

    with tab1:

        st.subheader(analysis.document_title)

        st.write(analysis.summary)

        st.subheader("Rule Distribution")

        if category_counts:

            chart_data = [
                {
                    "Category": category,
                    "Rules": count
                }
                for category, count
                in category_counts.items()
            ]

            st.bar_chart(
                chart_data,
                x="Category",
                y="Rules",
                color="#818CF8"
            )

            st.dataframe(
                chart_data,
                hide_index=True,
                use_container_width=True
            )

        else:
            st.info("No rules to display.")


    # ======================================
    # TAB 2: EXTRACTED RULES
    # ======================================

    with tab2:

        st.subheader("Intelligent Rule Explorer")

        categories = sorted(category_counts.keys())

        filter_col, search_col = st.columns(2)

        with filter_col:

            selected_category = st.selectbox(
                "Filter by category",
                ["All Categories"] + categories
            )

        with search_col:

            search_query = st.text_input(
                "Search rules",
                placeholder="Eligibility, deadline..."
            )

        filtered_rules = []

        for rule in rules:

            category_match = (
                selected_category == "All Categories"
                or rule.category == selected_category
            )

            searchable_text = (
                f"{rule.title} "
                f"{rule.description} "
                f"{rule.condition} "
                f"{rule.evidence}"
            ).lower()

            search_match = (
                search_query.lower()
                in searchable_text
            )

            if category_match and search_match:
                filtered_rules.append(rule)

        st.caption(
            f"Showing {len(filtered_rules)} "
            f"of {len(rules)} rules"
        )

        icons = {
            "Eligibility": "🎯",
            "Requirement": "📌",
            "Restriction": "🚫",
            "Deadline": "⏰",
            "Exception": "⚠️",
            "Other": "📄"
        }

        for rule in filtered_rules:

            with st.container(border=True):

                st.caption(
                    f"{rule.rule_id} | {rule.category}"
                )

                st.subheader(
                    f"{icons.get(rule.category, '📄')} "
                    f"{rule.title}"
                )

                st.write(rule.description)

                left, right = st.columns(2)

                with left:
                    st.markdown("**Condition**")
                    st.write(rule.condition)

                with right:
                    st.markdown("**Consequence**")
                    st.write(rule.consequence)

                if rule.exceptions:

                    st.markdown("**Exceptions**")

                    for exception in rule.exceptions:
                        st.write("•", exception)

                with st.expander(
                    f"View source evidence — "
                    f"Page {rule.source_page}"
                ):

                    st.success(
                        "Quotation matched "
                        "with source text."
                    )

                    st.text(rule.evidence)


    # ======================================
    # TAB 3: EVIDENCE
    # ======================================

    with tab3:

        st.subheader("Source Evidence Inspector")

        st.write(
            "Inspect the original text supporting "
            "each extracted rule."
        )

        page_lookup = {
            page["page"]: page["text"]
            for page in pages
        }

        if rules:

            selected_index = st.selectbox(
                "Select a rule",
                options=list(range(len(rules))),
                format_func=lambda index: (
                    f"{rules[index].rule_id} — "
                    f"{rules[index].title}"
                )
            )

            selected_rule = rules[selected_index]

            st.markdown("**Supporting quotation**")

            st.text(selected_rule.evidence)

            st.info(
                f"Source: PDF page "
                f"{selected_rule.source_page}"
            )

            with st.expander(
                "Read full source page",
                expanded=True
            ):

                st.text(
                    page_lookup.get(
                        selected_rule.source_page,
                        "Source unavailable."
                    )
                )

        else:
            st.info("No evidence available.")


    # ======================================
    # TAB 4: EXPORT
    # ======================================

    with tab4:

        st.subheader("Export Intelligence Report")

        st.write(
            "Download the structured rules, "
            "conditions and supporting evidence."
        )

        report = analysis.model_dump_json(indent=2)

        st.download_button(
            label="📥 Download JSON Report",
            data=report,
            file_name="niyamlens_analysis.json",
            mime="application/json",
            use_container_width=True
        )

        with st.expander("Preview JSON data"):

            st.code(report, language="json")


# ==========================================
# ORIGINAL DOCUMENT PREVIEW
# ==========================================

st.divider()

with st.expander("📄 Original Document Preview"):

    for page in pages:

        st.markdown(f"### Page {page['page']}")

        st.text(
            page["text"] or "No readable text."
        )

        st.divider()


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "NiyamLens AI | Evidence-grounded document "
    "intelligence | Secret Santa Hackathon 2026"
)

st.caption(
    "AI-generated analysis is for informational "
    "purposes and requires human verification."
)
