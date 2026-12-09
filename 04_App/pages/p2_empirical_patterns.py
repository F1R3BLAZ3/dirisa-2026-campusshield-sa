"""Page 2 — Empirical Patterns, Spatial Hotspots & Financial Exposure."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.loader import (
    load_acled_clean,
    load_dhet_clean,
    load_features_scad,
    load_scad_with_ops,
)
from utils.theme import (
    ACCENT_BLUE,
    CHART_PALETTE,
    CRITICAL_RED,
    ELEVATED_AMBER,
    LOW_GREEN,
    NAVY,
    PLOTLY_CONFIG,
    apply_plotly_theme,
    fmt_int,
    fmt_pct,
    fmt_zar,
    render_callout,
    render_hero,
    render_kpi_card,
)


def render() -> None:
    """Render Page 2: Empirical Patterns, Spatial Hotspots & Financial Exposure."""
    scad = load_scad_with_ops()
    scad_fe = load_features_scad()
    acled = load_acled_clean()
    dhet = load_dhet_clean()

    render_hero(
        eyebrow="Compulsory Objective 1 • Empirical Evidence & Spatial Exposure",
        title="Spatial Hotspots, Academic-Calendar Spikes & Institutional Losses",
        subtitle=(
            "Interactive exploration across South Africa's 9 provinces, 51 public universities and "
            "TVET colleges, SCAD-OPs institutional domains, and 29 years of ACLED demonstration dynamics."
        ),
    )

    # Interactive filter bar
    f1, f2, f3 = st.columns([1.3, 1.0, 1.4])
    provinces = ["All Provinces"] + sorted(acled["admin1"].dropna().unique().tolist())
    with f1:
        sel_prov = st.selectbox("Province filter", provinces, index=0, key="p2_prov")
    with f2:
        sel_sector = st.segmented_control(
            "DHET sector filter",
            options=["All", "University", "TVET"],
            default="All",
            key="p2_sector",
        )
        if sel_sector is None:
            sel_sector = "All"
    with f3:
        min_yr, max_yr = int(acled["year"].min()), int(acled["year"].max())
        yr_range = st.slider(
            "ACLED year window",
            min_value=min_yr,
            max_value=max_yr,
            value=(min_yr, max_yr),
            key="p2_yrs",
        )

    # Apply filters
    acled_filt = acled[(acled["year"] >= yr_range[0]) & (acled["year"] <= yr_range[1])].copy()
    if sel_prov != "All Provinces":
        acled_filt = acled_filt[acled_filt["admin1"] == sel_prov]

    dhet_filt = dhet.copy()
    if sel_prov != "All Provinces":
        dhet_filt = dhet_filt[dhet_filt["province"] == sel_prov]
    if sel_sector != "All":
        dhet_filt = dhet_filt[dhet_filt["sector_type"] == sel_sector]

    scad_merged = scad.merge(
        scad_fe[["eventid", "scad_province_inferred", "target_escalated"]],
        on="eventid",
        how="left",
    )
    scad_filt = scad_merged.copy()
    if sel_prov != "All Provinces":
        scad_filt = scad_filt[scad_filt["scad_province_inferred"] == sel_prov]

    # Filtered summary KPIs
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Filtered DHET Losses",
            fmt_zar(float(dhet_filt["damage_cost_zar"].sum())),
            f"{fmt_int(len(dhet_filt))} disclosure rows ({fmt_int(dhet_filt['institution_code'].nunique())} institutions)",
            accent="red",
        )
    with k2:
        riot_pct = (acled_filt["event_type"].eq("Riots").mean() * 100.0) if len(acled_filt) else 0.0
        render_kpi_card(
            "ACLED Protests & Riots",
            fmt_int(len(acled_filt)),
            f"Riot share: {fmt_pct(riot_pct)} across {yr_range[0]}–{yr_range[1]}",
            accent="blue",
        )
    with k3:
        he_cnt = int(acled_filt["acled_higher_ed_screen_flag"].sum())
        he_riot = (acled_filt.loc[acled_filt["acled_higher_ed_screen_flag"], "event_type"].eq("Riots").mean() * 100.0) if he_cnt else 0.0
        render_kpi_card(
            "ACLED Higher-Ed Aid Hits",
            fmt_int(he_cnt),
            f"Screening aid only (not ground truth); riot share: {fmt_pct(he_riot)}",
            accent="amber",
        )
    with k4:
        esc_pct = (scad_filt["target_escalated"].mean() * 100.0) if len(scad_filt) else 0.0
        render_kpi_card(
            "SCAD Filtered Events",
            fmt_int(len(scad_filt)),
            f"Escalation rate: {fmt_pct(esc_pct)} (1990–2017)",
            accent="navy",
        )

    # Interactive South Africa Spatial Map
    st.markdown("### Interactive South Africa Unrest & Institutional Damage Map")
    map_col1, map_col2 = st.columns([3, 1])
    with map_col2:
        show_he_only = st.toggle(
            "Higher-ed hits only",
            value=True,
            key="p2_map_he",
            help="Displays only ACLED events matching higher-education screening keywords (not verified ground-truth labels).",
        )
        st.caption(
            "**Map legend:** Crimson bubbles show DHET/SA News damaged institutions sized by verified ZAR loss. "
            "Blue (Protests) and Amber (Riots) points show ACLED demonstration hotspots."
        )

    acled_map_df = acled_filt[acled_filt["acled_higher_ed_screen_flag"]].copy() if show_he_only else acled_filt.copy()
    if len(acled_map_df) > 2500:
        acled_map_df = acled_map_df.sample(2500, random_state=42)

    dhet_agg = (
        dhet_filt.groupby(["institution_code", "institution_std", "sector_type", "province", "latitude", "longitude"], as_index=False)
        .agg(total_zar=("damage_cost_zar", "sum"), n_reports=("damage_cost_zar", "count"))
    )

    fig_map = go.Figure()
    if len(acled_map_df) > 0:
        riot_mask = acled_map_df["event_type"] == "Riots"
        for is_riot, label, clr in [(False, "ACLED Protests", ACCENT_BLUE), (True, "ACLED Riots", ELEVATED_AMBER)]:
            sub = acled_map_df[riot_mask == is_riot]
            if len(sub) > 0:
                fig_map.add_trace(
                    go.Scattermap(
                        lat=sub["latitude"],
                        lon=sub["longitude"],
                        mode="markers",
                        marker=dict(size=6, color=clr, opacity=0.55),
                        name=label,
                        text=sub["location"] + " (" + sub["admin1"] + ") • " + sub["year"].astype(str),
                        hovertemplate="<b>%{text}</b><br>Type: " + label + "<extra></extra>",
                    )
                )

    if len(dhet_agg) > 0:
        max_loss = max(float(dhet_agg["total_zar"].max()), 1.0)
        sizes = 10.0 + 26.0 * np.sqrt(dhet_agg["total_zar"] / max_loss)
        hover_txt = [
            f"<b>{r['institution_std']} ({r['institution_code']})</b><br>"
            f"Sector: {r['sector_type']} | Province: {r['province']}<br>"
            f"Verified Damage: {fmt_zar(r['total_zar'])} ({int(r['n_reports'])} disclosure(s))"
            for _, r in dhet_agg.iterrows()
        ]
        fig_map.add_trace(
            go.Scattermap(
                lat=dhet_agg["latitude"],
                lon=dhet_agg["longitude"],
                mode="markers",
                marker=dict(size=sizes, color=CRITICAL_RED, opacity=0.88),
                name="DHET / SA News Damaged Institutions",
                text=hover_txt,
                hovertemplate="%{text}<extra></extra>",
            )
        )

    center_lat = float(dhet_agg["latitude"].mean()) if len(dhet_agg) and sel_prov != "All Provinces" else -28.8
    center_lon = float(dhet_agg["longitude"].mean()) if len(dhet_agg) and sel_prov != "All Provinces" else 24.8
    zoom_lvl = 5.8 if sel_prov != "All Provinces" else 4.4
    fig_map.update_layout(
        map=dict(style="carto-positron", center=dict(lat=center_lat, lon=center_lon), zoom=zoom_lvl),
        height=470,
        margin=dict(l=0, r=0, t=12, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0.01),
    )
    with map_col1:
        st.plotly_chart(
            fig_map,
            width="stretch",
            config={**PLOTLY_CONFIG, "scrollZoom": False},
            alt="Interactive map of South African protests and institutional damage",
        )

    # 2x2 Analytical Charts Grid
    st.markdown("### Temporal, Institutional & Financial Patterns")
    r1c1, r1c2 = st.columns(2)

    # Chart A: Academic Calendar Escalation Rates (SCAD + ACLED Higher-Ed comparison)
    with r1c1:
        cal_windows = [
            ("Registration (Jan–Feb)", "sa_is_registration_window"),
            ("NSFAS Windows (Feb/Mar/Aug)", "sa_is_nsfas_window"),
            ("Mid-Year Exams (May–Jun)", "sa_is_midyear_exam"),
            ("Final Exams (Oct–Nov)", "sa_is_final_exam"),
            ("Academic Breaks (Jul/Dec)", "sa_is_academic_break"),
        ]
        cal_rows = []
        ac_he = acled_filt[acled_filt["acled_higher_ed_screen_flag"]].copy()
        ac_he_mo = ac_he["event_date"].dt.month
        for label, col_name in cal_windows:
            sc_sub = scad_fe[scad_fe[col_name] == 1]
            sc_rate = float(sc_sub["target_escalated"].mean() * 100.0) if len(sc_sub) else 0.0
            if "registration" in col_name:
                ac_sub = ac_he[ac_he_mo.isin([1, 2])]
            elif "nsfas" in col_name:
                ac_sub = ac_he[ac_he_mo.isin([2, 3, 8])]
            elif "midyear" in col_name:
                ac_sub = ac_he[ac_he_mo.isin([5, 6])]
            elif "final" in col_name:
                ac_sub = ac_he[ac_he_mo.isin([10, 11])]
            else:
                ac_sub = ac_he[ac_he_mo.isin([7, 12])]
            ac_rate = float(ac_sub["event_type"].eq("Riots").mean() * 100.0) if len(ac_sub) else 0.0
            cal_rows.append({"Window": label, "SCAD Escalation (%)": round(sc_rate, 1), "ACLED Higher-Ed Riot (%)": round(ac_rate, 1)})
        cal_df = pd.DataFrame(cal_rows)
        fig_cal = go.Figure()
        fig_cal.add_trace(go.Bar(x=cal_df["Window"], y=cal_df["SCAD Escalation (%)"], name="SCAD Escalation (%)", marker_color=NAVY))
        fig_cal.add_trace(go.Bar(x=cal_df["Window"], y=cal_df["ACLED Higher-Ed Riot (%)"], name="ACLED Higher-Ed Riot (%)", marker_color=ELEVATED_AMBER))
        fig_cal.update_layout(barmode="group")
        apply_plotly_theme(fig_cal, height=440, title="Escalation & Riot Rates by Academic Calendar Window")
        fig_cal.update_layout(
            margin=dict(l=52, r=24, t=60, b=132),
            legend=dict(orientation="h", yanchor="top", y=-0.44, xanchor="center", x=0.5, title_text=""),
        )
        fig_cal.update_yaxes(title="Rate (%)")
        st.plotly_chart(
            fig_cal,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Bar chart of escalation and riot rates by academic calendar window",
        )

    # Chart B: SCAD-OPs Domain Escalation Comparison (highlighting Domain 09 Education)
    with r1c2:
        dom_labels = {
            "01": "Dom 01: Executive / Presidency",
            "04": "Dom 04: Political Parties",
            "07": "Dom 07: Labour & Unions",
            "08": "Dom 08: Police & Security",
            "09": "Dom 09: Education (Focus)",
            "12": "Dom 12: Regional / Municipal Gov",
            "15": "Dom 15: Economic / Business",
            "18": "Dom 18: Militant / Armed Groups",
        }
        dom_rows = []
        for code, lbl in dom_labels.items():
            sub = scad_merged[scad_merged[f"ops_dom{code}_any"] == 1]
            if len(sub) > 0:
                dom_rows.append({
                    "Domain": lbl,
                    "Events": len(sub),
                    "Escalation Rate (%)": round(float(sub["target_escalated"].mean() * 100.0), 2),
                    "Highlight": "Education (Domain 09)" if code == "09" else "Other OP Domains",
                })
        dom_df = pd.DataFrame(dom_rows).sort_values("Escalation Rate (%)", ascending=True)
        fig_dom = px.bar(
            dom_df,
            x="Escalation Rate (%)",
            y="Domain",
            orientation="h",
            color="Highlight",
            color_discrete_map={"Education (Domain 09)": CRITICAL_RED, "Other OP Domains": NAVY},
            text=[f"{r['Escalation Rate (%)']:.1f}% (n={fmt_int(r['Events'])})" for _, r in dom_df.iterrows()],
        )
        fig_dom.add_vline(x=12.80, line_dash="dash", line_color="#94A3B8", opacity=0.55, layer="below")
        fig_dom.add_annotation(
            x=12.80,
            y=1.07,
            yref="paper",
            xanchor="left",
            xshift=4,
            text="SCAD Mean (12.8%)",
            showarrow=False,
            font=dict(size=11, color="#486581"),
        )
        fig_dom.update_traces(textposition="outside", cliponaxis=False)
        apply_plotly_theme(fig_dom, height=440, title="SCAD-OPs Escalation by Domain (1990–2016)")
        fig_dom.update_layout(
            margin=dict(l=180, r=68, t=72, b=104),
            legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="center", x=0.5, title_text=""),
        )
        fig_dom.update_xaxes(range=[0, max(dom_df["Escalation Rate (%)"].max() * 1.32, 30)])
        fig_dom.update_yaxes(title="", categoryorder="total ascending")
        st.plotly_chart(
            fig_dom,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Horizontal bar chart comparing escalation rates across SCAD-OPs domains",
        )

    r2c1, r2c2 = st.columns(2)

    # Chart C: ACLED Long-Term Protests vs Riots Trajectory
    with r2c1:
        use_he_traj = st.toggle("Filter to higher-ed screening aid (2 022 rows)", value=False, key="p2_traj_he")
        traj_src = acled_filt[acled_filt["acled_higher_ed_screen_flag"]] if use_he_traj else acled_filt
        traj = traj_src.groupby(["year", "event_type"], as_index=False).size().rename(columns={"size": "Events"})
        fig_traj = px.line(
            traj,
            x="year",
            y="Events",
            color="event_type",
            markers=True,
            color_discrete_map={"Protests": ACCENT_BLUE, "Riots": CRITICAL_RED},
        )
        title_traj = "ACLED Higher-Ed Screened Trajectory (Screening Aid)" if use_he_traj else "ACLED South Africa Protests vs. Riots (1997–2025)"
        apply_plotly_theme(fig_traj, height=400, title=title_traj)
        fig_traj.update_layout(legend_title_text="")
        fig_traj.update_xaxes(title="Year")
        st.plotly_chart(
            fig_traj,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Line chart of ACLED South Africa protests and riots over time",
        )

    # Chart D: Top Damaged Institutions & University vs TVET Split
    with r2c2:
        top_inst = (
            dhet_filt.groupby(["institution_code", "institution_std", "sector_type"], as_index=False)["damage_cost_zar"]
            .sum()
            .sort_values("damage_cost_zar", ascending=False)
            .head(12)
            .iloc[::-1]
        )
        if len(top_inst) > 0:
            fig_inst = px.bar(
                top_inst,
                x="damage_cost_zar",
                y="institution_code",
                orientation="h",
                color="sector_type",
                color_discrete_map={"University": NAVY, "TVET": ELEVATED_AMBER},
                text=[fmt_zar(v, 0) for v in top_inst["damage_cost_zar"]],
                hover_data={"institution_std": True, "damage_cost_zar": ":,.2f"},
            )
            fig_inst.update_traces(textposition="outside", cliponaxis=False)
            apply_plotly_theme(fig_inst, height=415, title="Top Damaged Institutions (Verified DHET & SA News ZAR)")
            fig_inst.update_layout(
                margin=dict(l=105, r=68, t=60, b=114),
                legend=dict(orientation="h", yanchor="top", y=-0.35, xanchor="center", x=0.5, title_text=""),
            )
            fig_inst.update_xaxes(range=[0, float(top_inst["damage_cost_zar"].max()) * 1.36], title="Verified Reported Damage (ZAR)")
            fig_inst.update_yaxes(title="", categoryorder="total ascending")
            st.plotly_chart(
                fig_inst,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt="Horizontal bar chart of top damaged institutions in ZAR",
            )
        else:
            st.info("No DHET damage disclosures match the selected province and sector filters.")

    render_callout(
        title="Post-2017 Higher-Ed Grievance & Calendar Subset (n = 1 039, 2017–2024 Screening Aid)",
        body=(
            "Distinct from the full 1997–2025 ACLED higher-education screen (2 022 rows across 22 109 events), "
            "the 1 039 post-2017 higher-ed grievance subset (2017–2024) peaks during Q1 registration and NSFAS "
            "disbursement windows (218 February and 206 March events). Keyword screening aids identify "
            "Funding / Financial Aid (30.9%, n = 321) and Accommodation (19.3%, n = 201) as the most frequent "
            "operational themes (associative patterns, non-causal; screening aids kept outside X)."
        ),
        variant="info",
    )

    render_callout(
        title="Sectoral Concentration & Empirical Takeaway",
        body=(
            "Across all 61 verified disclosures (R345 781 504.97), public universities account for "
            "R336 448 327.97 (97.30% across 30 records / 20 universities) while TVET colleges account "
            "for R9 333 177.00 (2.70% across 31 colleges). In SCAD-OPs, Domain 09 (Education) exhibits a "
            "42.50% escalation rate (17 of 40 events) — more than triple the 12.80% national baseline (associative pattern, non-causal)."
        ),
        variant="warn",
    )
