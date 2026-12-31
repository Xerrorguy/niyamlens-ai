
from html import escape

import networkx as nx
from pyvis.network import Network


CATEGORY_COLORS = {
    "Eligibility": "#3B82F6",
    "Requirement": "#8B5CF6",
    "Restriction": "#EF4444",
    "Deadline": "#F59E0B",
    "Exception": "#EC4899",
    "Other": "#64748B"
}

STATUS_COLORS = {
    "Satisfied": "#22C55E",
    "Violated": "#EF4444",
    "Unknown": "#F59E0B",
    "Not Applicable": "#64748B"
}


def safe_text(value):
    return escape(str(value or ""))


def build_evidence_graph(
    analysis,
    decision=None,
    selected_category="All Categories",
    show_evidence=True,
    show_decisions=True
):
    graph = nx.DiGraph()

    document_id = "document"

    graph.add_node(
        document_id,
        label="Source Document",
        title=safe_text(analysis.document_title),
        color="#6366F1",
        shape="box",
        size=35,
        level=0
    )

    assessments = {}

    if decision:
        assessments = {
            item["rule_id"]: item
            for item in decision.get("assessments", [])
        }

    visible_rules = 0

    for index, rule in enumerate(
        analysis.rules, start=1
    ):
        if (
            selected_category != "All Categories"
            and rule.category != selected_category
        ):
            continue

        visible_rules += 1

        rule_id = f"R-{index:03d}"
        category_id = f"category-{rule.category}"

        category_color = CATEGORY_COLORS.get(
            rule.category,
            "#64748B"
        )

        graph.add_node(
            category_id,
            label=rule.category,
            title=safe_text(rule.category),
            color=category_color,
            shape="ellipse",
            size=25,
            level=1
        )

        graph.add_edge(
            document_id,
            category_id,
            title="Contains category"
        )

        rule_title = str(rule.title)

        short_title = (
            rule_title[:35] + "..."
            if len(rule_title) > 35
            else rule_title
        )

        graph.add_node(
            rule_id,
            label=f"{rule_id}\n{short_title}",
            title=(
                f"<b>{safe_text(rule.title)}</b><br>"
                f"{safe_text(rule.description)}<br><br>"
                f"Condition: {safe_text(rule.condition)}"
                f"<br>Consequence: "
                f"{safe_text(rule.consequence)}"
            ),
            color=category_color,
            shape="box",
            size=20,
            level=2
        )

        graph.add_edge(
            category_id,
            rule_id,
            title="Contains rule"
        )

        if show_evidence:

            evidence_id = f"evidence-{rule_id}"

            graph.add_node(
                evidence_id,
                label=f"Evidence\nPage {rule.source_page}",
                title=(
                    f"<b>PDF Page {rule.source_page}</b>"
                    f"<br>{safe_text(rule.evidence)}"
                ),
                color="#0D9488",
                shape="box",
                size=16,
                level=3
            )

            graph.add_edge(
                rule_id,
                evidence_id,
                title="Supported by",
                color="#2DD4BF"
            )

        if show_decisions and rule_id in assessments:

            assessment = assessments[rule_id]

            status = assessment.get(
                "status", "Unknown"
            )

            decision_id = f"decision-{rule_id}"

            graph.add_node(
                decision_id,
                label=status,
                title=(
                    f"<b>{safe_text(status)}</b><br>"
                    f"{safe_text(assessment.get('reasoning'))}"
                ),
                color=STATUS_COLORS.get(
                    status,
                    "#64748B"
                ),
                shape="box",
                size=18,
                level=3
            )

            graph.add_edge(
                rule_id,
                decision_id,
                title="Evaluated as",
                color=STATUS_COLORS.get(
                    status,
                    "#64748B"
                )
            )

    return graph, visible_rules


def render_evidence_graph(
    graph,
    layout="Hierarchical"
):
    network = Network(
        height="650px",
        width="100%",
        bgcolor="#0F172A",
        font_color="#E2E8F0",
        directed=True,
        cdn_resources="in_line"
    )

    for node_id, attributes in graph.nodes(
        data=True
    ):
        network.add_node(
            node_id,
            **attributes
        )

    for source, target, attributes in graph.edges(
        data=True
    ):
        network.add_edge(
            source,
            target,
            **attributes
        )

    if layout == "Hierarchical":

        network.set_options("""
        {
          "layout": {
            "hierarchical": {
              "enabled": true,
              "direction": "UD",
              "sortMethod": "directed",
              "levelSeparation": 150,
              "nodeSpacing": 180,
              "treeSpacing": 200
            }
          },
          "physics": {
            "enabled": false
          },
          "interaction": {
            "hover": true,
            "dragNodes": true,
            "dragView": true,
            "zoomView": true,
            "navigationButtons": true
          },
          "nodes": {
            "font": {
              "size": 13,
              "color": "#FFFFFF"
            },
            "borderWidth": 1,
            "margin": 12
          },
          "edges": {
            "smooth": {
              "type": "cubicBezier"
            },
            "arrows": {
              "to": {
                "enabled": true,
                "scaleFactor": 0.5
              }
            }
          }
        }
        """)

    else:

        network.set_options("""
        {
          "layout": {
            "hierarchical": {
              "enabled": false
            }
          },
          "physics": {
            "enabled": true,
            "solver": "forceAtlas2Based",
            "forceAtlas2Based": {
              "gravitationalConstant": -80,
              "springLength": 180,
              "springConstant": 0.04,
              "damping": 0.6
            },
            "stabilization": {
              "iterations": 200
            }
          },
          "interaction": {
            "hover": true,
            "dragNodes": true,
            "dragView": true,
            "zoomView": true,
            "navigationButtons": true
          },
          "nodes": {
            "font": {
              "size": 13,
              "color": "#FFFFFF"
            },
            "margin": 12
          },
          "edges": {
            "arrows": {
              "to": {
                "enabled": true,
                "scaleFactor": 0.5
              }
            }
          }
        }
        """)

    return network.generate_html(
        notebook=False
    )


def get_graph_statistics(graph):
    return {
        "nodes": graph.number_of_nodes(),
        "connections": graph.number_of_edges(),
        "categories": sum(
            node.startswith("category-")
            for node in graph.nodes
        ),
        "evidence_nodes": sum(
            node.startswith("evidence-")
            for node in graph.nodes
        )
    }
