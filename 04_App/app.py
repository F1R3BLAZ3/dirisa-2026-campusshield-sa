"""CampusShield SA — Executive Multi-Page Streamlit Application."""

from __future__ import annotations

import streamlit as st

from pages import (
    p1_executive_brief,
    p2_empirical_patterns,
    p3_early_warning_simulator,
    p4_awareness_calculator,
    p5_model_governance,
    p6_sasria_synthetic_sandbox,
)
from utils.theme import inject_executive_css, render_sidebar_brand

st.set_page_config(
    page_title="CampusShield SA | DIRISA SDC 2026",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_executive_css()
render_sidebar_brand()

navigation = st.navigation(
    [
        st.Page(
            p1_executive_brief.render,
            title="Executive Brief",
            icon=":material/shield:",
            url_path="executive-brief",
            default=True,
        ),
        st.Page(
            p2_empirical_patterns.render,
            title="Empirical Patterns & Map",
            icon=":material/public:",
            url_path="empirical-patterns",
        ),
        st.Page(
            p3_early_warning_simulator.render,
            title="Early-Warning Simulator",
            icon=":material/notifications_active:",
            url_path="early-warning-simulator",
        ),
        st.Page(
            p4_awareness_calculator.render,
            title="Awareness Calculator",
            icon=":material/calculate:",
            url_path="awareness-calculator",
        ),
        st.Page(
            p5_model_governance.render,
            title="Model Benchmarks & Governance",
            icon=":material/analytics:",
            url_path="model-governance",
        ),
        st.Page(
            p6_sasria_synthetic_sandbox.render,
            title="Sasria Synthetic Sandbox",
            icon=":material/science:",
            url_path="sasria-synthetic-sandbox",
        ),
    ],
    position="sidebar",
)

navigation.run()
