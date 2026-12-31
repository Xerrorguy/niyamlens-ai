
import hashlib
import json
import unicodedata
from collections import Counter

import streamlit as st

from core.pdf_processor import extract_pdf_text
from core.rule_extractor import extract_rules
from core.decision_engine import simulate_decision
from core.graph_dashboard import show_graph_dashboard

from core.ui import (
    apply_styles,
    render_brand,
    render_hero,
    feature_card,
    section_header,
    rule_tag,
    render_footer
)


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="NiyamLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "analysis": None,
    "document_id": None,
    "document_name": None,
    "pages": [],
    "decision": None,
    "scenario_input": "",
    "navigation": "🏠 Overview",
    "upload_version": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def clear_analysis():

    st.session_state.analysis = None
    st.session_state.decision = None
    st.session_state.scenario_input = ""


def reset_workspace():

    clear_analysis()

    st.session_state.document_id = None
    st.session_state.document_name = None
    st.session_state.pages = []
    st.session_state.upload_version += 1
    st.session_state.navigation = "🏠 Overview"


def navigate(page):

    st.session_state.navigation = page


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def normalize_text(value):

    text = unicodedata.normalize(
        "NFKC", str(value or "")
    )

    return " ".join(
        text.casefold().split()
    )


def evidence_matches(rule, pages):

    source = next(
        (
            page["text"]
            for page in pages
            if str(page["page"])
            == str(rule.source_page)
        ),
        ""
    )

    quote = normalize_text(rule.evidence)

    return bool(
        quote and quote in normalize_text(source)
    )


def download_json(data, filename, label):

    content = json.dumps(
        data,
        indent=2,
        ensure_ascii=False
    )

    st.download_button(
        label,
        data=content,
        file_name=filename,
        mime="application/json",
        use_container_width=True
    )


def current_decision():

    decision = st.session_state.decision

    if not decision:
        return None

    if decision.get("scenario") != (
        st.session_state.scenario_input
    ):
        return None

    return decision


def status_message(status):

    if status in [
        "Satisfied",
        "Assessed Conditions Satisfied"
    ]:
        st.success(status)

    elif status in [
        "Violated",
        "Rule Conflict Detected"
    ]:
        st.error(status)

    elif status in [
        "Unknown",
        "More Information Required"
    ]:
        st.warning(status)

    else:
        st.info(status)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    render_brand()

    st.divider()

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "🏠 Overview",
            "📂 Documents",
            "🧠 Rule Explorer",
            "🛡️ Evidence Inspector",
            "⚡ Decision Simulator",
            "🌐 Evidence Graph",
            "📥 Reports"
        ],
        key="navigation",
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("WORKSPACE STATUS")

    if st.session_state.document_id:
        st.success("Document loaded")
        st.caption(
            st.session_state.document_name
        )
    else:
        st.info("Awaiting document")

    if st.session_state.analysis is not None:
        st.success("AI analysis ready")
    else:
        st.caption("AI analysis pending")

    if current_decision():
        st.success("Scenario evaluated")

    st.divider()

    st.button(
        "Reset Workspace",
        on_click=reset_workspace,
        use_container_width=True
    )

    st.caption("Version 1.0")
    st.caption("Secret Santa Hackathon 2026")


analysis = st.session_state.analysis
pages = st.session_state.pages

rules = (
    analysis.rules
    if analysis is not None
    else []
)


# ==========================================
# PAGE 1: OVERVIEW
# ==========================================

if page == "🏠 Overview":

    render_hero()

    if analysis is None:

        section_header(
            "PLATFORM CAPABILITIES",
            "Intelligence, beyond summarization"
        )

        features = [
            (
                "📄",
                "Document Intelligence",
                "Extract readable text from "
                "complex policy documents."
            ),
            (
                "🧠",
                "AI Rule Extraction",
                "Transform unstructured text "
                "into structured, actionable rules."
            ),
            (
                "🛡️",
                "Evidence Verification",
                "Check supporting quotations "
                "against original source pages."
            ),
            (
                "⚡",
                "Decision Simulator",
                "Evaluate what-if scenarios "
                "and identify missing information."
            ),
            (
                "🌐",
                "Evidence Graph",
                "Explore visual connections "
                "between rules and decisions."
            ),
            (
                "📥",
                "Intelligence Reports",
                "Export structured results "
                "for review and documentation."
            )
        ]

        for start in range(0, len(features), 3):

            columns = st.columns(3)

            for column, feature in zip(
                columns, features[start:start+3]
            ):
                with column:
                    feature_card(*feature)

        st.button(
            "🚀 Open Document Workspace",
            type="primary",
            use_container_width=True,
            on_click=navigate,
            args=("📂 Documents",)
        )

        st.divider()

        st.subheader("How NiyamLens works")

        st.markdown("""
        **Upload → Extract → Verify → Simulate → Explore**

        Every stage preserves a connection
        to the original document.
        """)

    else:

        section_header(
            "LIVE INTELLIGENCE",
            "Document Intelligence Dashboard"
        )

        matched = sum(
            evidence_matches(rule, pages)
            for rule in rules
        )

        categories = Counter(
            rule.category for rule in rules
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Extracted Rules",
            len(rules)
        )

        c2.metric(
            "Evidence Matched",
            f"{matched}/{len(rules)}"
        )

        c3.metric(
            "Source Pages",
            len(pages)
        )

        c4.metric(
            "Rule Categories",
            len(categories)
        )

        st.caption(
            "Evidence matching checks quotation "
            "presence, not correctness of interpretation."
        )

        left, right = st.columns([3, 2])

        with left:

            with st.container(border=True):

                st.subheader("Document Summary")
                st.markdown(
                    f"**{analysis.document_title}**"
                )
                st.write(analysis.summary)

        with right:

            with st.container(border=True):

                st.subheader("Rule Distribution")

                if categories:

                    st.bar_chart(
                        [
                            {
                                "Category": name,
                                "Rules": count
                            }
                            for name, count
                            in categories.items()
                        ],
                        x="Category",
                        y="Rules",
                        color="#818CF8"
                    )

                else:
                    st.info("No rules extracted.")

        decision = current_decision()

        if decision:

            st.subheader(
                "Latest Scenario Assessment"
            )

            status_message(
                decision["overall_status"]
            )

            st.write(decision["summary"])

        st.subheader("Quick Actions")

        c1, c2, c3 = st.columns(3)

        c1.button(
            "Explore Rules",
            on_click=navigate,
            args=("🧠 Rule Explorer",),
            use_container_width=True
        )

        c2.button(
            "Simulate Scenario",
            on_click=navigate,
            args=("⚡ Decision Simulator",),
            use_container_width=True
        )

        c3.button(
            "Explore Evidence Graph",
            on_click=navigate,
            args=("🌐 Evidence Graph",),
            use_container_width=True
        )


# ==========================================
# PAGE 2: DOCUMENT WORKSPACE
# ==========================================

elif page == "📂 Documents":

    section_header(
        "DOCUMENT INTELLIGENCE",
        "Document Workspace",
        "Upload a text-based policy, "
        "rulebook or guideline."
    )

    st.caption(
        "Use public, non-sensitive documents. "
        "Extracted text is sent to Gemini "
        "when AI analysis is requested."
    )

    uploaded_file = st.file_uploader(
        "Upload PDF document",
        type=["pdf"],
        key=(
            f"pdf_upload_"
            f"{st.session_state.upload_version}"
        )
    )

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()

        document_id = hashlib.sha256(
            file_bytes
        ).hexdigest()

        if document_id != (
            st.session_state.document_id
        ):

            clear_analysis()

            st.session_state.pages = []
            st.session_state.document_id = None
            st.session_state.document_name = None

            try:

                with st.spinner(
                    "Processing document..."
                ):

                    extracted_pages = (
                        extract_pdf_text(file_bytes)
                    )

                st.session_state.pages = (
                    extracted_pages
                )

                st.session_state.document_id = (
                    document_id
                )

                st.session_state.document_name = (
                    uploaded_file.name
                )

            except Exception as error:

                st.error(
                    "Unable to process this PDF."
                )

                st.caption(
                    f"Error type: "
                    f"{type(error).__name__}"
                )

    pages = st.session_state.pages

    if st.session_state.document_id:

        total_words = sum(
            len(p["text"].split())
            for p in pages
        )

        st.subheader(
            st.session_state.document_name
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Pages", len(pages))
        c2.metric("Words", f"{total_words:,}")
        c3.metric(
            "Status",
            "Ready" if total_words else "No text"
        )

        if not total_words:

            st.warning(
                "No readable text detected. "
                "Scanned PDFs require OCR."
            )

        else:

            st.success(
                "Document successfully processed."
            )

            st.divider()

            if st.button(
                "🧠 Analyse Document with AI",
                type="primary",
                use_container_width=True
            ):

                clear_analysis()

                try:

                    with st.spinner(
                        "Extracting rules and "
                        "source evidence..."
                    ):

                        st.session_state.analysis = (
                            extract_rules(pages)
                        )

                    st.rerun()

                except Exception as error:

                    st.error(
                        "AI analysis failed. "
                        "Check API configuration, "
                        "model availability and quota."
                    )

                    st.caption(
                        f"Error type: "
                        f"{type(error).__name__}"
                    )

            if st.session_state.analysis is not None:

                st.success(
                    "AI analysis completed."
                )

                st.button(
                    "Open Intelligence Dashboard",
                    on_click=navigate,
                    args=("🏠 Overview",),
                    use_container_width=True
                )

        st.subheader("Original Document")

        for source_page in pages:

            with st.expander(
                f"Page {source_page['page']}"
            ):

                st.text(
                    source_page["text"]
                    or "No readable text."
                )

    else:

        st.info(
            "Upload a PDF to begin analysis."
        )


# ==========================================
# ANALYSIS REQUIRED
# ==========================================

elif analysis is None:

    st.info(
        "Upload and analyse a document "
        "to unlock this module."
    )

    st.button(
        "Open Documents",
        on_click=navigate,
        args=("📂 Documents",),
        type="primary"
    )


# ==========================================
# PAGE 3: RULE EXPLORER
# ==========================================

elif page == "🧠 Rule Explorer":

    section_header(
        "STRUCTURED INTELLIGENCE",
        "Rule Explorer",
        "Search and inspect extracted rules."
    )

    categories = sorted({
        rule.category for rule in rules
    })

    c1, c2 = st.columns([2, 1])

    with c1:

        search = st.text_input(
            "Search rules",
            placeholder=(
                "Search eligibility, deadline..."
            )
        )

    with c2:

        category = st.selectbox(
            "Category",
            ["All Categories"] + categories
        )

    filtered = []

    for index, rule in enumerate(
        rules, start=1
    ):

        searchable = (
            f"{rule.title} "
            f"{rule.description} "
            f"{rule.condition} "
            f"{rule.evidence}"
        ).casefold()

        if (
            search.casefold() in searchable
            and (
                category == "All Categories"
                or rule.category == category
            )
        ):

            filtered.append((index, rule))

    st.caption(
        f"Showing {len(filtered)} "
        f"of {len(rules)} rules"
    )

    if not filtered:
        st.info("No matching rules found.")

    for index, rule in filtered:

        with st.container(border=True):

            rule_tag(
                f"R-{index:03d}",
                rule.category
            )

            st.subheader(rule.title)
            st.write(rule.description)

            c1, c2 = st.columns(2)

            with c1:

                st.markdown("**Condition**")
                st.write(rule.condition)

            with c2:

                st.markdown("**Consequence**")
                st.write(rule.consequence)

            if rule.exceptions:

                st.markdown("**Exceptions**")

                for exception in rule.exceptions:
                    st.write("•", exception)

            if evidence_matches(rule, pages):

                st.success(
                    "Source quotation matched"
                )

            else:

                st.warning(
                    "Quotation requires verification"
                )

            with st.expander(
                f"Source Evidence · "
                f"Page {rule.source_page}"
            ):

                st.text(rule.evidence)


# ==========================================
# PAGE 4: EVIDENCE INSPECTOR
# ==========================================

elif page == "🛡️ Evidence Inspector":

    section_header(
        "TRACEABLE AI",
        "Evidence Inspector",
        "Compare extracted quotations "
        "with original source pages."
    )

    matched = sum(
        evidence_matches(rule, pages)
        for rule in rules
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Rules", len(rules))
    c2.metric("Matched", matched)
    c3.metric(
        "Needs Review",
        len(rules) - matched
    )

    if rules:

        selected = st.selectbox(
            "Select a rule",
            list(range(len(rules))),
            format_func=lambda i: (
                f"R-{i+1:03d} — "
                f"{rules[i].title}"
            )
        )

        rule = rules[selected]

        st.subheader(rule.title)

        left, right = st.columns(2)

        with left:

            with st.container(border=True):

                st.subheader("Extracted Evidence")

                st.text(rule.evidence)

                st.caption(
                    f"PDF Page {rule.source_page}"
                )

                if evidence_matches(rule, pages):

                    st.success(
                        "Quotation found in source"
                    )

                else:

                    st.warning(
                        "Exact normalized quotation "
                        "not found"
                    )

        with right:

            with st.container(border=True):

                st.subheader("Original Source")

                source = next(
                    (
                        p["text"]
                        for p in pages
                        if str(p["page"])
                        == str(rule.source_page)
                    ),
                    "Source page unavailable."
                )

                with st.expander(
                    "Read source page",
                    expanded=True
                ):

                    st.text(source)

        st.caption(
            "A matched quotation does not "
            "guarantee correct AI interpretation."
        )

    else:

        st.info("No evidence available.")


# ==========================================
# PAGE 5: DECISION SIMULATOR
# ==========================================

elif page == "⚡ Decision Simulator":

    section_header(
        "WHAT-IF INTELLIGENCE",
        "Decision Simulator",
        "Evaluate hypothetical scenarios "
        "against extracted document rules."
    )

    st.caption(
        "Use fictional or non-sensitive scenarios. "
        "Scenario text is sent to Gemini."
    )

    def update_scenario():

        st.session_state.scenario_input = (
            st.session_state.scenario_editor
        )

    scenario = st.text_area(
        "Describe your scenario",
        value=st.session_state.scenario_input,
        placeholder=(
            "We are a team of five members "
            "using an existing GitHub repository."
        ),
        height=170,
        max_chars=5000,
        key="scenario_editor",
        on_change=update_scenario
    )

    st.session_state.scenario_input = scenario

    if st.button(
        "⚡ Evaluate Scenario",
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
                    "Evaluating applicable rules..."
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

    decision = current_decision()

    if (
        st.session_state.decision
        and decision is None
    ):

        st.info(
            "Scenario changed. "
            "Evaluate it again for updated results."
        )

    if decision:

        st.divider()

        st.subheader("Decision Assessment")

        status_message(
            decision["overall_status"]
        )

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

        for column, status in zip(
            columns, statuses
        ):

            column.metric(
                status,
                counts.get(status, 0)
            )

        st.bar_chart(
            [
                {
                    "Status": status,
                    "Rules": counts.get(status, 0)
                }
                for status in statuses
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

            with st.container(border=True):

                st.subheader(
                    "🔎 Missing Information"
                )

                for rule_id, missing in missing_items:

                    st.write(
                        f"• {rule_id}: {missing}"
                    )

        st.subheader("Rule-by-Rule Assessment")

        selected_status = st.selectbox(
            "Filter assessments",
            ["All Assessments"] + statuses
        )

        for item in assessments:

            if (
                selected_status != "All Assessments"
                and item["status"] != selected_status
            ):
                continue

            with st.container(border=True):

                rule_tag(
                    item["rule_id"],
                    item["category"]
                )

                st.subheader(
                    item["rule_title"]
                )

                status_message(item["status"])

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
                    f"Source Evidence · "
                    f"Page {item['source_page']}"
                ):

                    st.text(item["evidence"])

        download_json(
            decision,
            "niyamlens_decision.json",
            "Download Decision Report"
        )

        st.button(
            "🌐 Visualize Decision Graph",
            on_click=navigate,
            args=("🌐 Evidence Graph",),
            use_container_width=True
        )

        st.caption(
            "AI-assisted assessment of extracted "
            "rules only. Human review is required."
        )


# ==========================================
# PAGE 6: INTERACTIVE EVIDENCE GRAPH
# ==========================================

elif page == "🌐 Evidence Graph":

    st.caption("VISUAL INTELLIGENCE")

    show_graph_dashboard(
        analysis=analysis,
        decision=current_decision()
    )


# ==========================================
# PAGE 7: REPORTS
# ==========================================

elif page == "📥 Reports":

    section_header(
        "EXPORT CENTER",
        "Intelligence Reports",
        "Download structured intelligence "
        "for documentation and review."
    )

    analysis_report = analysis.model_dump(
        mode="json"
    )

    for index, rule_data in enumerate(
        analysis_report["rules"],
        start=1
    ):

        rule_data["rule_id"] = (
            f"R-{index:03d}"
        )

        rule_data["evidence_matched"] = (
            evidence_matches(
                rules[index-1],
                pages
            )
        )

    decision = current_decision()

    combined_report = {
        "application": "NiyamLens AI",
        "version": "1.0",
        "document": (
            st.session_state.document_name
        ),
        "analysis": analysis_report,
        "decision": decision,
        "disclaimer": (
            "AI-generated analysis requires "
            "human verification."
        )
    }

    with st.container(border=True):

        st.subheader(
            "📄 Document Intelligence Report"
        )

        st.write(
            "Structured rules, source quotations "
            "and evidence matching results."
        )

        download_json(
            analysis_report,
            "niyamlens_analysis.json",
            "Download Analysis JSON"
        )

    with st.container(border=True):

        st.subheader(
            "⚡ Decision Assessment Report"
        )

        if decision:

            download_json(
                decision,
                "niyamlens_decision.json",
                "Download Decision JSON"
            )

        else:

            st.info(
                "Run the Decision Simulator "
                "to generate this report."
            )

    with st.container(border=True):

        st.subheader(
            "📦 Complete Intelligence Report"
        )

        st.write(
            "Document analysis and available "
            "decision assessments in one file."
        )

        download_json(
            combined_report,
            "niyamlens_complete_report.json",
            "Download Complete Report"
        )

        with st.expander("Preview Report"):

            st.json(combined_report)


# ==========================================
# FOOTER
# ==========================================

render_footer()
