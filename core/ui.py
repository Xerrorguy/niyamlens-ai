
import streamlit as st
from html import escape


def apply_styles():

    st.markdown("""
    <style>

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #0B1220;
        border-right: 1px solid #243047;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(
            145deg, #111827, #151D30
        );
        border: 1px solid #29354D;
        border-radius: 16px;
        padding: 20px;
        min-height: 115px;
    }

    [data-testid="stMetricValue"] {
        font-weight: 700;
        color: #F1F5F9;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 10px;
        min-height: 44px;
        font-weight: 600;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #818CF8;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(
            110deg, #4F46E5, #7C3AED
        );
        border: none;
        color: white;
    }

    .hero {
        background: radial-gradient(
            ellipse at top right,
            #37306B,
            #111827 70%
        );
        border: 1px solid #373D63;
        border-radius: 22px;
        padding: 36px;
        margin-bottom: 24px;
    }

    .hero-label {
        color: #A5B4FC;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 14px;
    }

    .hero-title {
        font-size: clamp(30px, 4vw, 48px);
        font-weight: 800;
        line-height: 1.15;
        color: #F8FAFC;
        margin-bottom: 14px;
    }

    .hero-description {
        color: #CBD5E1;
        font-size: 16px;
        max-width: 720px;
        line-height: 1.7;
    }

    .brand {
        font-size: 25px;
        font-weight: 800;
        color: #F1F5F9;
        margin-bottom: 4px;
    }

    .brand-subtitle {
        color: #94A3B8;
        font-size: 12px;
        margin-bottom: 22px;
    }

    .feature-card {
        background: #111827;
        border: 1px solid #29354D;
        border-radius: 16px;
        padding: 22px;
        min-height: 190px;
        margin-bottom: 12px;
    }

    .feature-icon {
        font-size: 28px;
        margin-bottom: 12px;
    }

    .feature-title {
        font-size: 18px;
        font-weight: 700;
        color: #F1F5F9;
        margin-bottom: 8px;
    }

    .feature-description {
        color: #94A3B8;
        font-size: 14px;
        line-height: 1.6;
    }

    .section-label {
        color: #818CF8;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 8px;
    }

    .rule-tag {
        display: inline-block;
        background: #252450;
        color: #C7D2FE;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 12px;
        margin-bottom: 10px;
    }

    .footer {
        text-align: center;
        color: #64748B;
        font-size: 12px;
        padding: 20px;
        border-top: 1px solid #243047;
        margin-top: 30px;
    }

    </style>
    """, unsafe_allow_html=True)


def render_brand():

    st.markdown("""
    <div class="brand">🔍 NiyamLens AI</div>
    <div class="brand-subtitle">
        FROM DOCUMENTS TO DECISIONS
    </div>
    """, unsafe_allow_html=True)


def render_hero():

    st.markdown("""
    <div class="hero">
        <div class="hero-label">
            AI-POWERED POLICY INTELLIGENCE
        </div>
        <div class="hero-title">
            Complex rules.<br>
            Clear decisions.
        </div>
        <div class="hero-description">
            Transform complex policies, rulebooks
            and guidelines into structured rules,
            traceable evidence and intelligent
            scenario assessments.
        </div>
    </div>
    """, unsafe_allow_html=True)


def feature_card(icon, title, description):

    st.markdown(
        f"""
        <div class="feature-card">
            <div class="feature-icon">
                {escape(icon)}
            </div>
            <div class="feature-title">
                {escape(title)}
            </div>
            <div class="feature-description">
                {escape(description)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_header(label, title, description=""):

    st.markdown(
        f'<div class="section-label">'
        f'{escape(label)}</div>',
        unsafe_allow_html=True
    )

    st.header(title)

    if description:
        st.caption(description)


def rule_tag(rule_id, category):

    st.markdown(
        f'<div class="rule-tag">'
        f'{escape(str(rule_id))} · '
        f'{escape(str(category))}</div>',
        unsafe_allow_html=True
    )


def render_footer():

    st.markdown("""
    <div class="footer">
        NiyamLens AI · Version 1.0<br>
        Built for Secret Santa Hackathon 2026<br>
        AI-assisted intelligence.
        Human-verified decisions.
    </div>
    """, unsafe_allow_html=True)
