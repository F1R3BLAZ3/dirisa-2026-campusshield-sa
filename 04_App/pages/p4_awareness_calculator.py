"""Page 4 — Option 4: Consequence & Student Awareness Impact Calculator."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.theme import (
    ACCENT_BLUE,
    CRITICAL_RED,
    ELEVATED_AMBER,
    LOW_GREEN,
    NAVY,
    PLOTLY_CONFIG,
    apply_plotly_theme,
    fmt_int,
    fmt_zar,
    render_callout,
    render_hero,
    render_kpi_card,
)

BENCHMARK_SCENARIOS = {
    "CPUT Accommodation Benchmark (R9 700 000.00)": 9_700_000.00,
    "DHET Median Institutional Disclosure (R234 600.00)": 234_600.00,
    "CPUT 2020/21 DHET Report (R2 940 000.00)": 2_940_000.00,
    "UKZN 2020/21 DHET Report (R27 388 914.25)": 27_388_914.25,
    "UWC 2015/16 SA News Report (R46 544 446.00)": 46_544_446.00,
    "NWU 2015/16 SA News Report (R151 000 000.00)": 151_000_000.00,
    "Custom Rand Amount": None,
}


def render() -> None:
    """Render Page 4: Option 4 Consequence & Student Awareness Impact Calculator."""
    render_hero(
        eyebrow="Option 4 • Student-Centred Consequence & Opportunity-Cost Awareness",
        title="Consequence & Student Awareness Impact Calculator",
        subtitle=(
            "Translates prevented campus property damage into tangible student resources — "
            "residence beds, annual bursaries, computer labs, and protected academic calendar days — "
            "empowering SRCs and students to champion peaceful Section 17 protest."
        ),
    )

    c_left, c_right = st.columns([1.2, 1.0])
    with c_left:
        selected_bench = st.selectbox(
            "Select verified DHET / benchmark loss scenario",
            options=list(BENCHMARK_SCENARIOS.keys()),
            index=0,
            key="p4_benchmark",
        )
    with c_right:
        preset_val = BENCHMARK_SCENARIOS[selected_bench]
        if preset_val is None:
            custom_hdr = st.empty()
            damage_zar = float(
                st.slider(
                    "Custom prevented property damage (ZAR)",
                    min_value=100_000,
                    max_value=160_000_000,
                    value=10_000_000,
                    step=100_000,
                    key="p4_custom_zar",
                )
            )
            custom_hdr.markdown(f"**Selected Damage Scenario:** {fmt_zar(damage_zar)}")
        else:
            damage_zar = float(preset_val)
            st.metric("Selected Verified Benchmark", fmt_zar(damage_zar))

    with st.expander("Illustrative unit-cost assumptions (adjustable for campus workshops)", expanded=False):
        r1c1, r1c2 = st.columns(2)
        with r1c1:
            cost_bed = st.number_input("Cost per residence bed (ZAR)", min_value=50_000, max_value=600_000, value=250_000, step=10_000, key="p4_cost_bed")
        with r1c2:
            cost_bursary = st.number_input("Annual NSFAS/bursary package (ZAR)", min_value=30_000, max_value=200_000, value=95_000, step=5_000, key="p4_cost_bursary")
        r2c1, r2c2 = st.columns(2)
        with r2c1:
            cost_lab = st.number_input("Computer lab / library upgrade (ZAR)", min_value=250_000, max_value=5_000_000, value=1_200_000, step=50_000, key="p4_cost_lab")
        with r2c2:
            cost_per_day = st.number_input("Illustrative disruption cost per day (ZAR)", min_value=100_000, max_value=5_000_000, value=650_000, step=50_000, key="p4_cost_day")

    eq_beds = int(damage_zar // cost_bed)
    eq_bursaries = int(damage_zar // cost_bursary)
    eq_labs = round(damage_zar / cost_lab, 1)
    eq_days = max(1, int(round(damage_zar / cost_per_day)))

    st.markdown("### Prevented Loss Opportunity-Cost Equivalents")
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Student Residence Beds", fmt_int(eq_beds), f"At {fmt_zar(cost_bed, 0)} build/refurb per bed", accent="navy")
    with k2:
        render_kpi_card("Annual Bursary Packages", fmt_int(eq_bursaries), f"At {fmt_zar(cost_bursary, 0)} tuition + accommodation", accent="green")
    with k3:
        render_kpi_card("Computer Labs / Libraries", f"{eq_labs:.1f}", f"At {fmt_zar(cost_lab, 0)} per 60-seat lab upgrade", accent="blue")
    with k4:
        render_kpi_card("Academic Disruption Days", f"{fmt_int(eq_days)} days", f"Illustrative equivalent ({fmt_zar(cost_per_day, 0)}/day)", accent="amber")

    # Visual comparison of potential reallocation pathways (illustrative 100% each)
    st.markdown("### Student Value Reallocation Visualisation (If Prevented via Early Mediation)")
    realloc_df = pd.DataFrame([
        {
            "Student Resource Pathway": "Student Residence Capacity (Beds)",
            "Units Funded": float(eq_beds),
            "Allocated Budget (ZAR)": float(eq_beds * cost_bed),
            "Label": f"{fmt_int(eq_beds)} beds (~{fmt_zar(eq_beds * cost_bed, 0)})",
        },
        {
            "Student Resource Pathway": "Full Annual Bursary Packages",
            "Units Funded": float(eq_bursaries),
            "Allocated Budget (ZAR)": float(eq_bursaries * cost_bursary),
            "Label": f"{fmt_int(eq_bursaries)} bursaries (~{fmt_zar(eq_bursaries * cost_bursary, 0)})",
        },
        {
            "Student Resource Pathway": "Equipped Computer Labs / Libraries",
            "Units Funded": float(eq_labs),
            "Allocated Budget (ZAR)": float(eq_labs * cost_lab),
            "Label": f"{eq_labs:.1f} labs (~{fmt_zar(eq_labs * cost_lab, 0)})",
        },
    ])
    fig_realloc = px.bar(
        realloc_df,
        x="Units Funded",
        y="Student Resource Pathway",
        orientation="h",
        color="Student Resource Pathway",
        color_discrete_sequence=[NAVY, LOW_GREEN, ACCENT_BLUE],
        text=realloc_df["Label"],
    )
    fig_realloc.update_traces(textposition="outside", cliponaxis=False)
    apply_plotly_theme(fig_realloc, height=320, title=f"What {fmt_zar(damage_zar)} in Prevented Damage Can Fund Instead", legend_bottom=False)
    fig_realloc.update_layout(showlegend=False, margin=dict(l=225, r=76, t=58, b=48))
    fig_realloc.update_xaxes(range=[0, max(float(realloc_df["Units Funded"].max()), 1.0) * 1.52])
    fig_realloc.update_yaxes(title="")
    st.plotly_chart(
        fig_realloc,
        width="stretch",
        config=PLOTLY_CONFIG,
        alt="Horizontal bar chart showing student resources funded by prevented damage",
    )

    # Poster-ready comparison card
    st.markdown("### SRC & Campus Awareness Comparison Card")
    col_bad, col_good = st.columns(2, gap="medium")
    with col_bad:
        with st.container(border=True, height="stretch"):
            st.markdown(f"#### :material/local_fire_department: Escalated Destruction ({fmt_zar(damage_zar, 0)} Loss)")
            st.markdown(
                f"- **Campus Infrastructure Lost:** Libraries, lecture halls, and residences closed for emergency repairs.\n"
                f"- **Student Opportunity Cost:** Equivalent to **{fmt_int(eq_beds)} residence beds** or **{fmt_int(eq_bursaries)} annual bursaries** diverted into rebuilding.\n"
                f"- **Academic Risk:** Extended semester disruptions (~**{fmt_int(eq_days)} days** illustrative equivalent), delayed graduations, and lost meal/NSFAS access.\n"
                f"- **Insurance & Budget Drain:** >2 000% Sasria loss ratios force higher excesses and tighter campus maintenance budgets."
            )
    with col_good:
        with st.container(border=True, height="stretch"):
            st.markdown("#### :material/handshake: Protected Peaceful Protest + Early Mediation")
            st.markdown(
                f"- **Section 17 Protected:** Students assemble, picket, and present petitions peacefully without securitised bans.\n"
                f"- **Fast Friction Relief:** Early-warning alerts bring Management, SRCs, and NSFAS together 24–48 hours before flashpoints.\n"
                f"- **Resources Preserved:** Capital remains available for **{fmt_int(eq_beds)} beds**, **{fmt_int(eq_bursaries)} bursaries**, and **{eq_labs:.1f} lab upgrades**.\n"
                f"- **Academic Continuity:** Examinations, practicals, and graduations proceed safely on schedule."
            )

    fact_sheet_md = (
        f"# CampusShield SA — Student Awareness Fact Sheet\n\n"
        f"**Scenario Benchmark:** {selected_bench} ({fmt_zar(damage_zar)})\n\n"
        f"## What Preventing {fmt_zar(damage_zar)} in Property Damage Protects for Students\n"
        f"- **Residence Capacity:** ~{fmt_int(eq_beds)} student residence beds (at {fmt_zar(cost_bed, 0)}/bed)\n"
        f"- **Bursary Support:** ~{fmt_int(eq_bursaries)} full annual NSFAS/bursary packages (at {fmt_zar(cost_bursary, 0)}/year)\n"
        f"- **Learning Infrastructure:** ~{eq_labs:.1f} equipped computer labs / library upgrades (at {fmt_zar(cost_lab, 0)}/lab)\n"
        f"- **Academic Continuity:** ~{fmt_int(eq_days)} illustrative days of uninterrupted teaching and examination operations\n\n"
        f"> *Section 17 Constitutional Alignment: Peaceful, unarmed protest is a protected right. "
        f"CampusShield SA exists to resolve student grievances early and protect shared learning spaces.*\n"
    )
    st.download_button(
        label=":material/download: Download SRC Campus Awareness Fact Sheet (Markdown)",
        data=fact_sheet_md,
        file_name="campusshield_awareness_fact_sheet.md",
        mime="text/markdown",
        width="content",
        key="p4_download_factsheet",
    )

    render_callout(
        title="Methodology & Framing Note",
        body=(
            "Unit-cost equivalents are transparent, adjustable awareness benchmarks calibrated to South African "
            "higher-education infrastructure and NSFAS cost bands, paired directly with verified DHET and SA News "
            "damage disclosures (dhet_and_reference_clean.csv)."
        ),
        variant="info",
    )
