
import streamlit as st
import streamlit.components.v1 as components

from core.evidence_graph import (
    build_evidence_graph,
    render_evidence_graph,
    get_graph_statistics
)


def show_graph_dashboard(
    analysis,
    decision=None
):
    st.header("Interactive Evidence Graph")

    st.write(
        "Explore the relationships between "
        "document categories, extracted rules, "
        "source evidence and scenario assessments."
    )

    if not analysis.rules:
        st.info("Extract rules to generate a graph.")
        return

    categories = sorted({
        rule.category
        for rule in analysis.rules
    })

    col1, col2 = st.columns(2)

    with col1:

        selected_category = st.selectbox(
            "Rule category",
            ["All Categories"] + categories,
            key="graph_category"
        )

    with col2:

        layout = st.selectbox(
            "Graph layout",
            ["Hierarchical", "Force Directed"],
            key="graph_layout"
        )

    col3, col4 = st.columns(2)

    with col3:

        show_evidence = st.checkbox(
            "Show source evidence",
            value=True,
            key="graph_evidence"
        )

    with col4:

        show_decisions = st.checkbox(
            "Show decision assessments",
            value=True,
            disabled=decision is None,
            key="graph_decisions"
        )

    if decision is None:
        st.caption(
            "Run the What-if Decision Simulator "
            "to unlock decision assessment nodes."
        )

    graph, visible_rules = build_evidence_graph(
        analysis=analysis,
        decision=decision,
        selected_category=selected_category,
        show_evidence=show_evidence,
        show_decisions=show_decisions
    )

    stats = get_graph_statistics(graph)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Graph Nodes", stats["nodes"])
    c2.metric("Connections", stats["connections"])
    c3.metric("Visible Rules", visible_rules)
    c4.metric("Evidence Nodes", stats["evidence_nodes"])

    st.divider()

    st.markdown("**Graph Legend**")

    st.write(
        "🟣 Document / Requirement  |  "
        "🔵 Eligibility  |  "
        "🔴 Restriction  |  "
        "🟠 Deadline  |  "
        "🩷 Exception  |  "
        "🟢 Source Evidence"
    )

    st.caption(
        "Hover over nodes to inspect their details. "
        "Scroll to zoom and drag to explore."
    )

    try:

        graph_html = render_evidence_graph(
            graph,
            layout
        )

        components.html(
            graph_html,
            height=680,
            scrolling=False
        )

        st.download_button(
            "Download Interactive Graph",
            data=graph_html,
            file_name="niyamlens_evidence_graph.html",
            mime="text/html",
            use_container_width=True
        )

    except Exception as error:

        st.error(
            "Unable to render the evidence graph."
        )

        st.caption(
            f"Error type: {type(error).__name__}"
        )

    st.divider()

    st.subheader("Graph Connection Inspector")

    connections = [
        {
            "Source": graph.nodes[source]["label"],
            "Relationship": attributes.get(
                "title", ""
            ),
            "Target": graph.nodes[target]["label"]
        }
        for source, target, attributes
        in graph.edges(data=True)
    ]

    st.dataframe(
        connections,
        hide_index=True,
        use_container_width=True
    )

    st.caption(
        "The graph visualizes extracted relationships. "
        "It does not independently prove that the "
        "AI's interpretation is correct."
    )
