"""Page 1 — Executive Command Brief & Problem Framing."""

from __future__ import annotations

import streamlit as st

from utils.loader import (
    load_acled_clean,
    load_dhet_clean,
    load_model_metrics,
    load_scad_with_ops,
)
from utils.theme import (
    fmt_int,
    fmt_pct,
    fmt_zar,
    render_callout,
    render_hero,
    render_kpi_card,
)


def render() -> None:
    """Render Page 1: Executive Command Brief & Problem Framing."""
    scad = load_scad_with_ops()
    acled = load_acled_clean()
    dhet = load_dhet_clean()
    metrics = load_model_metrics()

    total_damage = float(dhet["damage_cost_zar"].sum())
    n_inst = int(dhet["institution_code"].nunique())
    n_records = len(dhet)

    render_hero(
        eyebrow="CampusShield SA • Sasria SOC Ltd × Higher Education Decision Support",
        title="From Reactive Post-Loss Payouts to Proactive Campus Mediation",
        subtitle=(
            "Integrating historical social-conflict archives (SCAD 1990–2017, ACLED 1997–2025) "
            "with official DHET & SA News property-loss disclosures to enable non-securitised "
            "early warning (Option 3) and student-centred consequence awareness (Option 4)."
        ),
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            label="Verified Institutional Damage",
            value=fmt_zar(total_damage),
            subtitle=f"{fmt_int(n_records)} positive-damage records across {fmt_int(n_inst)} institutions",
            accent="red",
        )
    with c2:
        render_kpi_card(
            label="Sasria Student-Unrest Benchmark",
            value=">2 000% Loss Ratio",
            subtitle="+64% claims severity surge over the 5-year student-unrest review window",
            accent="amber",
        )
    with c3:
        render_kpi_card(
            label="Deduplicated SCAD Events",
            value=fmt_int(len(scad)),
            subtitle="1990–2017 (sublocal = 1); 1 086 matched to SCAD-OPs (40 Domain 09 Education)",
            accent="navy",
        )
    with c4:
        render_kpi_card(
            label="Cleaned SA ACLED Protests & Riots",
            value=fmt_int(len(acled)),
            subtitle="1997–2025 (13 450 Protests + 8 659 Riots); 2 022 higher-ed screened rows",
            accent="blue",
        )

    st.markdown("### Integrated Solution Architecture (Objectives 1–2 + Options 3 & 4)")
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        with st.container(border=True, height="stretch"):
            st.markdown("#### :material/insights: Objective 1: Empirical Evidence")
            st.write(
                "Maps spatial hotspots, SA academic-calendar spikes (registration, NSFAS, exams), "
                "and institutional financial exposure across 20 universities and 31 TVET colleges."
            )
            st.caption("Explore on: Empirical Patterns & Map")
    with a2:
        with st.container(border=True, height="stretch"):
            scad_rf = metrics[(metrics["track"] == "Track_A_SCAD") & (metrics["eval_scope"] == "overall_5fold_cv") & (metrics["model"] == "RandomForest") & (metrics["threshold"] == 0.30)]
            rec_str = fmt_pct(float(scad_rf["recall_mean"].iloc[0]) * 100) if len(scad_rf) else "73.8%"
            st.markdown("#### :material/model_training: Objective 2: Predictive Risk")
            st.write(
                f"Leakage-free 5-fold CV models achieve **{rec_str} early-warning Recall** on SCAD "
                "(88.2% on OP Domain 09 Education) and **89.6% Recall** on ACLED violent riots, with live SHAP drivers."
            )
            st.caption("Explore on: Model Benchmarks & Governance")
    with a3:
        with st.container(border=True, height="stretch"):
            st.markdown("#### :material/notifications_active: Option 3: Early Intervention")
            st.write(
                "Interactive early-warning simulator scoring protest escalation risk in real time "
                "and generating a 4-party non-securitised mediation playbook."
            )
            st.caption("Explore on: Early-Warning Simulator")
    with a4:
        with st.container(border=True, height="stretch"):
            st.markdown("#### :material/campaign: Option 4: Student Awareness")
            st.write(
                "Translates prevented infrastructure losses into tangible student opportunity costs: "
                "residence beds, NSFAS bursary packages, and computer lab upgrades."
            )
            st.caption("Explore on: Awareness Calculator")

    st.markdown("### Four-Party Collaborative Intervention Loop")
    p1, p2, p3, p4 = st.columns(4)
    with p1:
        with st.container(border=True, height="stretch"):
            st.markdown("**1. Sasria SOC Ltd**")
            st.caption("Risk-transfer & prevention partner")
            st.write(
                "Funds proactive campus resilience grants, fire-safety readiness, and neutral mediation "
                "support ahead of high-risk academic calendar windows."
            )
    with p2:
        with st.container(border=True, height="stretch"):
            st.markdown("**2. University & TVET Management**")
            st.caption("Institutional operations & friction relief")
            st.write(
                "Resolves registration blocks, NSFAS allowance bottlenecks, and residence shortfalls "
                "within 24–48 hours before grievances escalate."
            )
    with p3:
        with st.container(border=True, height="stretch"):
            st.markdown("**3. Student Representative Councils (SRCs)**")
            st.caption("Co-governance & peaceful marshalling")
            st.write(
                "Co-owns early-warning dialogue tables, briefs marshals on Section 17 peaceful assembly, "
                "and amplifies student opportunity-cost awareness."
            )
    with p4:
        with st.container(border=True, height="stretch"):
            st.markdown("**4. Students & Ecosystem Bodies**")
            st.caption("NSFAS, DHET & campus communities")
            st.write(
                "Protects shared learning infrastructure (libraries, residences, labs) while safeguarding "
                "constitutional rights to peaceful demonstration."
            )

    render_callout(
        title="Scientific Integrity, Non-Causal Framing & Track Isolation",
        body=(
            "SCAD (1990–2017) and ACLED (1997–2025) are conflict event archives, not Sasria insurance "
            "claims ledgers. Verified ZAR damage figures reside exclusively in dhet_and_reference_clean.csv "
            "(R345 781 504.97 across 61 positive-damage disclosures). Model outputs and SHAP attributions reflect "
            "statistical pre-event associations (non-causal) with screening aids kept outside X; synthetic "
            "Track C simulations remain strictly quarantined on Page 6."
        ),
        variant="info",
    )

    nav_pages = st.session_state.get("_nav_pages", {})
    if all(k in nav_pages for k in ("empirical", "simulator", "awareness", "governance")):
        st.markdown("#### 60-Second Judge Walkthrough")
        st.caption("Follow the interactive story step-by-step across CampusShield SA:")
        j1, j2, j3, j4 = st.columns(4)
        with j1:
            st.page_link(nav_pages["empirical"], label="1. Empirical Hotspots", icon=":material/public:", width="stretch")
        with j2:
            st.page_link(nav_pages["simulator"], label="2. Early-Warning Simulator", icon=":material/notifications_active:", width="stretch")
        with j3:
            st.page_link(nav_pages["awareness"], label="3. Awareness Calculator", icon=":material/calculate:", width="stretch")
        with j4:
            st.page_link(nav_pages["governance"], label="4. Benchmarks & Governance", icon=":material/analytics:", width="stretch")
