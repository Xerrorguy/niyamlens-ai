
import hashlib
import json
from collections import Counter

import streamlit as st

from core.pdf_processor import extract_pdf_text
from core.rule_extractor import extract_rules
from core.decision_engine import simulate_decision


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

.hero h3 {
    color: #e0e7ff;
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

defaults = {
    "analysis": None,
    "document_id": None,
    "pages": [],
    "decision": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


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
    st.write("⚡ What-if Decision Simulator")

    st.divider()

    st.subheader("Upcoming Modules")

    st.caption("🌐 Interactive Evidence Graph")

    st.divider()

    st.caption("Secret Santa Hackathon 2026")
    st.caption("Version 0.3 | Decision Intelligence")

    if st.button(
        "Reset Analysis",
        use_container_width=True
    ):
        st.session_state.analysis = None
        st.session_state.decision = None
        st.session_state.pop("scenario_input", None)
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
        Understand rules. Simulate decisions.
        Trace the evidence.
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
    st.session_state.decision = None
    st.session_state.pop("scenario_input", None)

    st.info(
        "Upload a PDF to begin your "
        "document intelligence journey."
    )

    col1, col2, col3, col4 = st.columns(4)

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
            "Trace rules back to "
            "original source evidence."
        )

    with col4:
        st.subheader("⚡ Simulate")
        st.write(
            "Evaluate real-world scenarios "
            "against document rules."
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
    st.session_state.decision = None
    st.session_state.pages = []
    st.session_state.document_id = None
    st.session_state.pop("scenario_input", None)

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
# AI RULE EXTRACTION
# ==========================================

st.divider()

if st.button(
    "🧠 Analyse Document with AI",
    type="primary",
    use_container_width=True
):

    st.session_state.analysis = None
    st.session_state.decision = None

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

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Overview",
        "🧠 Extracted Rules",
        "🛡️ Evidence",
        "📥 Export",
        "⚡ Decision Simulator"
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

        for index, rule in enumerate(rules, start=1):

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

                filtered_rules.append((index, rule))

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

        for index, rule in filtered_rules:

            with st.container(border=True):

                st.caption(
                    f"R-{index:03d} | {rule.category}"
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
    # TAB 3: EVIDENCE INSPECTOR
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
                    f"R-{index + 1:03d} — "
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
    # TAB 4: JSON EXPORT
    # ======================================

    with tab4:

        st.subheader("Export Intelligence Report")

        st.write(
            "Download the structured rules, "
            "conditions and supporting evidence."
        )

        report_data = analysis.model_dump()

        # Keep exported IDs consistent with simulator
        for index, rule_data in enumerate(
            report_data["rules"], start=1
        ):
            rule_data["rule_id"] = f"R-{index:03d}"

        report = json.dumps(
            report_data,
            indent=2,
            ensure_ascii=False
        )

        st.download_button(
            label="📥 Download JSON Report",
            data=report,
            file_name="niyamlens_analysis.json",
            mime="application/json",
            use_container_width=True
        )

        with st.expander("Preview JSON data"):

            st.code(report, language="json")


    # ======================================
    # TAB 5: WHAT-IF DECISION SIMULATOR
    # ======================================

    with tab5:

        st.header("⚡ What-if Decision Simulator")

        st.write(
            "Describe a situation and evaluate it "
            "against the extracted document rules."
        )

        st.caption(
            "Use fictional or non-sensitive scenarios. "
            "Scenario text is sent to the AI provider. "
            "This is an AI-assisted assessment."
        )

        scenario = st.text_area(
            "Describe your scenario",
            placeholder=(
                "I am participating solo, using a "
                "new GitHub repository, but my project "
                "was developed before the hackathon."
            ),
            height=150,
            max_chars=5000,
            key="scenario_input"
        )

        if not rules:

            st.warning(
                "Extract rules before running "
                "the decision simulator."
            )

        if st.button(
            "⚡ Simulate Decision",
            type="primary",
            use_container_width=True,
            disabled=not rules
        ):

            st.session_state.decision = None

            if not scenario.strip():

                st.warning(
                    "Please enter a scenario."
                )

            else:

                try:

                    with st.spinner(
                        "Evaluating rules, conditions "
                        "and missing information..."
                    ):

                        st.session_state.decision = (
                            simulate_decision(
                                scenario,
                                rules
                            )
                        )

                except Exception as error:

                    st.error(
                        "Decision simulation failed. "
                        "Check the API connection "
                        "and model availability."
                    )

                    st.caption(
                        f"Error type: "
                        f"{type(error).__name__}"
                    )


        # ==================================
        # DECISION RESULTS
        # ==================================

        decision = st.session_state.decision

        if decision is not None:

            if decision["scenario"] != scenario:

                st.info(
                    "Scenario changed. Run the "
                    "simulator again for updated results."
                )

            else:

                st.divider()

                st.subheader("Decision Assessment")

                status = decision["overall_status"]

                if status == "Rule Conflict Detected":

                    st.error(
                        "❌ Rule Conflict Detected"
                    )

                elif status == "More Information Required":

                    st.warning(
                        "⚠️ More Information Required"
                    )

                elif status == "Assessed Conditions Satisfied":

                    st.success(
                        "✅ Assessed Conditions Satisfied"
                    )

                else:

                    st.info(status)

                st.caption(
                    "AI-generated assessment, "
                    "not an official eligibility decision."
                )

                st.write(decision["summary"])

                assessments = decision["assessments"]

                counts = Counter(
                    item["status"]
                    for item in assessments
                )

                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Satisfied",
                    counts.get("Satisfied", 0)
                )

                c2.metric(
                    "Violated",
                    counts.get("Violated", 0)
                )

                c3.metric(
                    "Unknown",
                    counts.get("Unknown", 0)
                )

                c4.metric(
                    "Not Applicable",
                    counts.get("Not Applicable", 0)
                )


                # ==========================
                # ASSESSMENT DISTRIBUTION
                # ==========================

                st.subheader("Assessment Distribution")

                assessment_chart = [
                    {
                        "Status": name,
                        "Rules": counts.get(name, 0)
                    }
                    for name in [
                        "Satisfied",
                        "Violated",
                        "Unknown",
                        "Not Applicable"
                    ]
                ]

                st.bar_chart(
                    assessment_chart,
                    x="Status",
                    y="Rules",
                    color="#818CF8"
                )


                # ==========================
                # MISSING INFORMATION
                # ==========================

                missing_items = []

                for item in assessments:

                    if item["status"] == "Unknown":

                        for missing in item[
                            "missing_information"
                        ]:

                            missing_items.append(
                                (
                                    item["rule_id"],
                                    missing
                                )
                            )

                if missing_items:

                    st.subheader(
                        "🔎 Missing Information"
                    )

                    with st.container(border=True):

                        st.warning(
                            "Additional information "
                            "is required for some rules."
                        )

                        for rule_id, missing in missing_items:

                            st.write(
                                f"• {rule_id}: {missing}"
                            )


                # ==========================
                # RULE-BY-RULE ASSESSMENT
                # ==========================

                st.subheader(
                    "Rule-by-Rule Assessment"
                )

                selected_status = st.selectbox(
                    "Filter assessments",
                    [
                        "All Assessments",
                        "Satisfied",
                        "Violated",
                        "Unknown",
                        "Not Applicable"
                    ],
                    key="decision_status_filter"
                )

                status_icons = {
                    "Satisfied": "✅",
                    "Violated": "❌",
                    "Unknown": "⚠️",
                    "Not Applicable": "➖"
                }

                visible_assessments = [
                    item
                    for item in assessments
                    if selected_status == "All Assessments"
                    or item["status"] == selected_status
                ]

                st.caption(
                    f"Showing {len(visible_assessments)} "
                    f"of {len(assessments)} assessments"
                )

                for item in visible_assessments:

                    with st.container(border=True):

                        st.caption(
                            f"{item['rule_id']} | "
                            f"{item['category']}"
                        )

                        st.subheader(
                            f"{status_icons[item['status']]} "
                            f"{item['rule_title']}"
                        )

                        if item["status"] == "Satisfied":

                            st.success("Satisfied")

                        elif item["status"] == "Violated":

                            st.error("Violated")

                        elif item["status"] == "Unknown":

                            st.warning("Unknown")

                        else:

                            st.info("Not Applicable")

                        st.markdown("**Reasoning**")

                        st.write(item["reasoning"])

                        if item["missing_information"]:

                            st.markdown(
                                "**Missing Information**"
                            )

                            for missing in item[
                                "missing_information"
                            ]:

                                st.write("•", missing)

                        st.markdown("**Suggested Action**")

                        st.write(
                            item["suggested_action"]
                        )

                        with st.expander(
                            f"🛡️ Source Evidence — "
                            f"Page {item['source_page']}"
                        ):

                            st.text(item["evidence"])

                            st.caption(
                                "Evidence inherited from "
                                "the source-matched rule."
                            )


                # ==========================
                # DECISION REPORT EXPORT
                # ==========================

                st.divider()

                st.subheader(
                    "📥 Export Decision Report"
                )

                decision_report = json.dumps(
                    decision,
                    indent=2,
                    ensure_ascii=False
                )

                st.download_button(
                    "Download Decision Report",
                    data=decision_report,
                    file_name="niyamlens_decision.json",
                    mime="application/json",
                    use_container_width=True
                )

                with st.expander(
                    "Preview Decision JSON"
                ):

                    st.code(
                        decision_report,
                        language="json"
                    )

                st.caption(
                    "Assessment covers extracted rules "
                    "only. Human verification is required."
                )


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
    "NiyamLens AI | Evidence-grounded Decision "
    "Intelligence | Secret Santa Hackathon 2026"
)

st.caption(
    "AI-generated analysis is for informational "
    "purposes and requires human verification."
)
