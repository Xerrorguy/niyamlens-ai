
import hashlib
import json
from collections import Counter

import streamlit as st

from core.pdf_processor import extract_pdf_text
from core.rule_extractor import extract_rules
from core.decision_engine import simulate_decision
from core.graph_dashboard import show_graph_dashboard


st.set_page_config(
    page_title="NiyamLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)


# CUSTOM STYLING

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stMetric"] {
    background: rgba(99,102,241,0.08);
    border: 1px solid rgba(129,140,248,0.25);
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
    font-size: 42px;
    margin: 0;
}

.hero h3 {
    color: #e0e7ff;
}

.hero p {
    color: #c7d2fe;
}
</style>
""", unsafe_allow_html=True)


# SESSION STATE

defaults = {
    "analysis": None,
    "document_id": None,
    "pages": [],
    "decision": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_analysis():
    st.session_state.analysis = None
    st.session_state.decision = None
    st.session_state.pop("scenario_input", None)


def json_export(data, filename, label):
    report = json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    )

    st.download_button(
        label,
        data=report,
        file_name=filename,
        mime="application/json",
        use_container_width=True
    )

    with st.expander("Preview JSON"):
        st.code(report, language="json")


# SIDEBAR

with st.sidebar:

    st.title("🔍 NiyamLens AI")
    st.caption("From Documents to Decisions")

    st.divider()
    st.subheader("Workspace")

    st.write("📄 Document Intelligence")
    st.write("🧠 AI Rule Extraction")
    st.write("🛡️ Evidence Verification")
    st.write("📊 Rule Analytics")
    st.write("⚡ Decision Simulator")
    st.write("🌐 Interactive Evidence Graph")

    st.divider()

    st.caption("Secret Santa Hackathon 2026")
    st.caption("Version 0.4 | Evidence Intelligence")

    if st.button(
        "Reset Analysis",
        use_container_width=True
    ):
        reset_analysis()
        st.rerun()


# HERO

st.markdown("""
<div class="hero">
    <h1>NiyamLens AI</h1>
    <h3>From Documents to Decisions</h3>
    <p>
        Understand complex rules. Verify source
        evidence. Simulate decisions. Explore
        intelligent evidence graphs.
    </p>
</div>
""", unsafe_allow_html=True)


# DOCUMENT UPLOAD

st.subheader("📂 Document Workspace")

uploaded_file = st.file_uploader(
    "Upload a policy, rulebook or guideline",
    type=["pdf"]
)

st.caption(
    "Use public, text-based PDFs. "
    "Extracted text is sent to Gemini "
    "when AI analysis is requested."
)

if uploaded_file is None:

    reset_analysis()
    st.session_state.document_id = None
    st.session_state.pages = []

    st.info("Upload a PDF to get started.")

    columns = st.columns(4)

    features = [
        ("📄 Understand", "Extract document text."),
        ("🧠 Analyse", "Identify structured rules."),
        ("⚡ Simulate", "Evaluate scenarios."),
        ("🌐 Explore", "Visualize evidence links.")
    ]

    for column, feature in zip(
        columns, features
    ):
        with column:
            st.subheader(feature[0])
            st.write(feature[1])

    st.stop()


# PDF PROCESSING

file_bytes = uploaded_file.getvalue()

document_id = hashlib.sha256(
    file_bytes
).hexdigest()

if document_id != st.session_state.document_id:

    reset_analysis()
    st.session_state.pages = []
    st.session_state.document_id = None

    try:

        with st.spinner("Processing document..."):

            st.session_state.pages = (
                extract_pdf_text(file_bytes)
            )

        st.session_state.document_id = document_id

    except Exception:

        st.error("Unable to read this PDF.")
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

c1, c2, c3 = st.columns(3)

c1.metric("Total Pages", len(pages))
c2.metric("Total Words", f"{total_words:,}")
c3.metric("Status", "Ready")


# AI ANALYSIS

st.divider()

if st.button(
    "🧠 Analyse Document with AI",
    type="primary",
    use_container_width=True
):

    reset_analysis()

    try:

        with st.spinner(
            "Extracting rules and evidence..."
        ):

            st.session_state.analysis = (
                extract_rules(pages)
            )

        st.success("AI analysis completed!")

    except Exception as error:

        st.error(
            "AI analysis failed. Check API "
            "configuration, model and quota."
        )

        st.caption(
            f"Error type: {type(error).__name__}"
        )


analysis = st.session_state.analysis


# INTELLIGENCE DASHBOARD

if analysis is not None:

    rules = analysis.rules

    category_counts = Counter(
        rule.category for rule in rules
    )

    st.divider()
    st.header("📊 Intelligence Dashboard")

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
        "Quotation matching confirms source text, "
        "not necessarily correct interpretation."
    )

    tabs = st.tabs([
        "📋 Overview",
        "🧠 Extracted Rules",
        "🛡️ Evidence",
        "📥 Export",
        "⚡ Decision Simulator",
        "🌐 Evidence Graph"
    ])


    # TAB 1: OVERVIEW

    with tabs[0]:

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
            st.info("No rules extracted.")


    # TAB 2: RULE EXPLORER

    with tabs[1]:

        st.subheader("Intelligent Rule Explorer")

        left, right = st.columns(2)

        with left:

            category = st.selectbox(
                "Filter by category",
                ["All Categories"]
                + sorted(category_counts.keys()),
                key="rule_category"
            )

        with right:

            search = st.text_input(
                "Search rules",
                placeholder="Eligibility, deadline..."
            )

        filtered = []

        for index, rule in enumerate(
            rules, start=1
        ):

            category_match = (
                category == "All Categories"
                or rule.category == category
            )

            searchable = (
                f"{rule.title} "
                f"{rule.description} "
                f"{rule.condition} "
                f"{rule.evidence}"
            ).lower()

            if (
                category_match
                and search.lower() in searchable
            ):
                filtered.append((index, rule))

        st.caption(
            f"Showing {len(filtered)} "
            f"of {len(rules)} rules"
        )

        for index, rule in filtered:

            with st.container(border=True):

                st.caption(
                    f"R-{index:03d} | {rule.category}"
                )

                st.subheader(rule.title)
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
                    f"Source evidence — "
                    f"Page {rule.source_page}"
                ):

                    st.text(rule.evidence)


    # TAB 3: EVIDENCE INSPECTOR

    with tabs[2]:

        st.subheader("Source Evidence Inspector")

        page_lookup = {
            page["page"]: page["text"]
            for page in pages
        }

        if rules:

            selected_index = st.selectbox(
                "Select a rule",
                list(range(len(rules))),
                format_func=lambda i: (
                    f"R-{i+1:03d} — "
                    f"{rules[i].title}"
                ),
                key="evidence_rule"
            )

            rule = rules[selected_index]

            st.markdown("**Supporting quotation**")
            st.text(rule.evidence)

            st.info(
                f"Source: PDF page {rule.source_page}"
            )

            with st.expander(
                "Read full source page",
                expanded=True
            ):

                st.text(
                    page_lookup.get(
                        rule.source_page,
                        "Source unavailable."
                    )
                )

        else:
            st.info("No evidence available.")


    # TAB 4: EXPORT

    with tabs[3]:

        st.subheader("Export Intelligence Report")

        report_data = analysis.model_dump()

        for index, rule_data in enumerate(
            report_data["rules"], start=1
        ):
            rule_data["rule_id"] = f"R-{index:03d}"

        json_export(
            report_data,
            "niyamlens_analysis.json",
            "Download JSON Report"
        )


    # TAB 5: DECISION SIMULATOR

    with tabs[4]:

        st.header("⚡ What-if Decision Simulator")

        st.write(
            "Evaluate a scenario against "
            "the extracted document rules."
        )

        st.caption(
            "Use fictional or non-sensitive scenarios. "
            "Scenario text is sent to the AI provider."
        )

        scenario = st.text_area(
            "Describe your scenario",
            placeholder=(
                "We are a team of five members "
                "using an old GitHub repository."
            ),
            height=150,
            max_chars=5000,
            key="scenario_input"
        )

        if st.button(
            "Simulate Decision",
            type="primary",
            use_container_width=True,
            disabled=not rules
        ):

            st.session_state.decision = None

            if not scenario.strip():

                st.warning("Please enter a scenario.")

            else:

                try:

                    with st.spinner(
                        "Evaluating scenario..."
                    ):

                        st.session_state.decision = (
                            simulate_decision(
                                scenario,
                                rules
                            )
                        )

                except Exception as error:

                    st.error(
                        "Decision simulation failed."
                    )

                    st.caption(
                        f"Error type: "
                        f"{type(error).__name__}"
                    )

        decision = st.session_state.decision

        if decision is not None:

            if decision["scenario"] != scenario:

                st.info(
                    "Scenario changed. "
                    "Run the simulator again."
                )

            else:

                st.divider()
                st.subheader("Decision Assessment")

                status = decision["overall_status"]

                if status == "Rule Conflict Detected":
                    st.error(status)

                elif status == "More Information Required":
                    st.warning(status)

                elif status == "Assessed Conditions Satisfied":
                    st.success(status)

                else:
                    st.info(status)

                st.write(decision["summary"])

                assessments = decision["assessments"]

                counts = Counter(
                    item["status"]
                    for item in assessments
                )

                statuses = [
                    "Satisfied",
                    "Violated",
                    "Unknown",
                    "Not Applicable"
                ]

                columns = st.columns(4)

                for column, name in zip(
                    columns, statuses
                ):
                    column.metric(
                        name,
                        counts.get(name, 0)
                    )

                st.subheader(
                    "Assessment Distribution"
                )

                st.bar_chart(
                    [
                        {
                            "Status": name,
                            "Rules": counts.get(name, 0)
                        }
                        for name in statuses
                    ],
                    x="Status",
                    y="Rules",
                    color="#818CF8"
                )

                missing_items = [
                    (item["rule_id"], missing)
                    for item in assessments
                    if item["status"] == "Unknown"
                    for missing in item.get(
                        "missing_information", []
                    )
                ]

                if missing_items:

                    st.subheader(
                        "🔎 Missing Information"
                    )

                    with st.container(border=True):

                        for rule_id, missing in missing_items:

                            st.write(
                                f"• {rule_id}: {missing}"
                            )

                st.subheader(
                    "Rule-by-Rule Assessment"
                )

                selected_status = st.selectbox(
                    "Filter assessments",
                    ["All Assessments"] + statuses,
                    key="decision_status_filter"
                )

                for item in assessments:

                    if (
                        selected_status != "All Assessments"
                        and item["status"] != selected_status
                    ):
                        continue

                    with st.container(border=True):

                        st.caption(
                            f"{item['rule_id']} | "
                            f"{item['category']}"
                        )

                        st.subheader(
                            item["rule_title"]
                        )

                        if item["status"] == "Satisfied":
                            st.success("Satisfied")

                        elif item["status"] == "Violated":
                            st.error("Violated")

                        elif item["status"] == "Unknown":
                            st.warning("Unknown")

                        else:
                            st.info(item["status"])

                        st.markdown("**Reasoning**")
                        st.write(item["reasoning"])

                        if item.get("missing_information"):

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
                            f"Source Evidence — "
                            f"Page {item['source_page']}"
                        ):
                            st.text(item["evidence"])

                st.divider()

                json_export(
                    decision,
                    "niyamlens_decision.json",
                    "Download Decision Report"
                )

                st.caption(
                    "AI-assisted assessment of "
                    "extracted rules only. "
                    "Human verification is required."
                )

                st.info(
                    "Open the Evidence Graph tab "
                    "to visualize these assessments."
                )


    # TAB 6: INTERACTIVE EVIDENCE GRAPH

    with tabs[5]:

        current_decision = (
            st.session_state.decision
        )

        current_scenario = (
            st.session_state.get(
                "scenario_input", ""
            )
        )

        if (
            current_decision is not None
            and current_decision["scenario"]
            != current_scenario
        ):
            current_decision = None

        show_graph_dashboard(
            analysis=analysis,
            decision=current_decision
        )


# ORIGINAL DOCUMENT

st.divider()

with st.expander(
    "📄 Original Document Preview"
):

    for page in pages:

        st.markdown(
            f"### Page {page['page']}"
        )

        st.text(
            page["text"] or "No readable text."
        )

        st.divider()


# FOOTER

st.divider()

st.caption(
    "NiyamLens AI | Version 0.4 | "
    "Secret Santa Hackathon 2026"
)

st.caption(
    "AI-generated analysis requires "
    "human verification."
)
