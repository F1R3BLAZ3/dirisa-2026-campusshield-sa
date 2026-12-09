"""Page 3 — Option 3: Live Campus Escalation Early-Warning Simulator."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import html
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.loader import (
    INSTITUTION_GEO_LOOKUP,
    LOCNUM_CATEGORIES,
    PROVINCE_COORDS,
    compute_single_row_shap,
    load_acled_pipeline,
    load_dhet_clean,
    load_features_acled,
    load_features_scad,
    load_model_metrics,
    load_scad_pipeline,
)
from utils.theme import (
    CRITICAL_RED,
    ELEVATED_AMBER,
    LOW_GREEN,
    NAVY,
    PLOTLY_CONFIG,
    apply_plotly_theme,
    fmt_int,
    fmt_pct,
    fmt_zar,
    fmt_zar_compact,
    friendly_feature_name,
    render_callout,
    render_hero,
    risk_badge_html,
)

PROV_ABBR: dict[str, str] = {
    "Western Cape": "WC",
    "KwaZulu-Natal": "KZN",
    "North West": "NW",
    "Gauteng": "GP",
    "Eastern Cape": "EC",
    "Free State": "FS",
    "Limpopo": "LP",
    "Mpumalanga": "MP",
    "Northern Cape": "NC",
}

PRESETS = {
    "cput_97m": {
        "label": "1. CPUT R9.7M Crisis",
        "institution": "CPUT",
        "cal_window": "Registration (Jan–Feb)",
        "locnum": 2,
        "npart": 4,
        "etype_label": "Limited / Campus Strike (etype 6)",
        "cgovtarget": True,
        "rgovtarget": True,
        "is_edu_actor": True,
        "mentions_dhet": True,
        "hist_loc_events": 12,
        "hist_loc_esc_rate": 0.42,
        "hist_nat_90d": 14,
    },
    "nsfas_bottleneck": {
        "label": "2. UKZN NSFAS Bottleneck",
        "institution": "UKZN",
        "cal_window": "NSFAS Windows (Feb/Mar/Aug)",
        "locnum": 2,
        "npart": 4,
        "etype_label": "Organised Demonstration (etype 1)",
        "cgovtarget": True,
        "rgovtarget": False,
        "is_edu_actor": True,
        "mentions_dhet": True,
        "hist_loc_events": 8,
        "hist_loc_esc_rate": 0.25,
        "hist_nat_90d": 10,
    },
    "routine_demo": {
        "label": "3. UCT Peaceful Demo",
        "institution": "UCT",
        "cal_window": "Mid-Year Exams (May–Jun)",
        "locnum": 2,
        "npart": 2,
        "etype_label": "Spontaneous Demonstration (etype 2)",
        "cgovtarget": False,
        "rgovtarget": False,
        "is_edu_actor": False,
        "mentions_dhet": False,
        "hist_loc_events": 2,
        "hist_loc_esc_rate": 0.00,
        "hist_nat_90d": 4,
    },
}

ETYPE_MAP = {
    "Organised Demonstration (etype 1)": 1,
    "Spontaneous Demonstration (etype 2)": 2,
    "Organised Riot (etype 3)": 3,
    "Spontaneous Riot (etype 4)": 4,
    "General Strike (etype 5)": 5,
    "Limited / Campus Strike (etype 6)": 6,
}


def _init_simulator_state() -> None:
    if "sim_inst" not in st.session_state:
        _apply_preset("cput_97m")


def _apply_preset(preset_key: str) -> None:
    p = PRESETS[preset_key]
    st.session_state["sim_inst"] = p["institution"]
    st.session_state["sim_cal"] = p["cal_window"]
    st.session_state["sim_locnum"] = p["locnum"]
    st.session_state["sim_npart"] = p["npart"]
    st.session_state["sim_etype"] = p["etype_label"]
    st.session_state["sim_cgov"] = p["cgovtarget"]
    st.session_state["sim_rgov"] = p["rgovtarget"]
    st.session_state["sim_edu_actor"] = p["is_edu_actor"]
    st.session_state["sim_dhet_mention"] = p["mentions_dhet"]
    st.session_state["sim_hist_loc_n"] = p["hist_loc_events"]
    st.session_state["sim_hist_loc_rate"] = p["hist_loc_esc_rate"]
    st.session_state["sim_hist_nat_90d"] = p["hist_nat_90d"]


def _build_scad_scenario_row(
    scad_df: pd.DataFrame,
    scad_cols: list[str],
    dhet_df: pd.DataFrame,
) -> tuple[pd.DataFrame, str, float, float]:
    """Construct a full 145-feature SCAD scenario row grounded in empirical medians."""
    row = scad_df[scad_cols].median(numeric_only=True).to_frame().T.copy()

    inst_code = st.session_state["sim_inst"]
    prov, lat, lon = INSTITUTION_GEO_LOOKUP.get(inst_code, ("Gauteng", -26.2041, 28.0473))

    # Academic calendar mapping
    cal_map = {
        "Registration (Jan–Feb)": (2, 1, 1, 0, 0, 0),
        "NSFAS Windows (Feb/Mar/Aug)": (3, 0, 1, 0, 0, 0),
        "Mid-Year Exams (May–Jun)": (5, 0, 0, 1, 0, 0),
        "Final Exams (Oct–Nov)": (10, 0, 0, 0, 1, 0),
        "Academic Breaks (Jul/Dec)": (7, 0, 0, 0, 0, 1),
    }
    mo, is_reg, is_nsfas, is_mid, is_fin, is_brk = cal_map[st.session_state["sim_cal"]]
    row["start_year"] = 2025
    row["start_month"] = mo
    row["start_quarter"] = (mo - 1) // 3 + 1
    row["start_day_of_week"] = 1
    row["start_day_of_year"] = mo * 28 - 10
    row["is_weekend"] = 0
    row["month_sin"] = np.sin(2 * np.pi * mo / 12.0)
    row["month_cos"] = np.cos(2 * np.pi * mo / 12.0)
    row["dow_sin"] = np.sin(2 * np.pi * 1 / 7.0)
    row["dow_cos"] = np.cos(2 * np.pi * 1 / 7.0)
    row["sa_is_registration_window"] = is_reg
    row["sa_is_nsfas_window"] = is_nsfas
    row["sa_is_midyear_exam"] = is_mid
    row["sa_is_final_exam"] = is_fin
    row["sa_is_academic_break"] = is_brk

    # Categorical locality (locnum) & coordinates
    loc_cat = int(st.session_state["sim_locnum"])
    row["latitude"] = lat
    row["longitude"] = lon
    row["location_precision_is_inexact"] = 0
    row["scad_province_is_unspecified"] = 1 if loc_cat == 7 else 0
    row["locnum_is_missing"] = 0
    for c in [col for col in scad_cols if col.startswith("locnum_cat_")]:
        row[c] = 1 if c.startswith(f"locnum_cat_{loc_cat}_") else 0
    row["gislocnum_is_missing"] = 0
    for g in range(1, 9):
        row[f"gislocnum_cat_{g}"] = 1 if g == min(loc_cat, 8) else 0

    # Event type & structure
    etype_val = ETYPE_MAP[st.session_state["sim_etype"]]
    for e in range(1, 11):
        row[f"etype_{e}"] = 1 if e == etype_val else 0
    row["is_demonstration_etype"] = 1 if etype_val in (1, 2) else 0
    row["is_riot_etype"] = 1 if etype_val in (3, 4) else 0
    row["is_strike_etype"] = 1 if etype_val in (5, 6) else 0
    row["is_organised_action_etype"] = 1 if etype_val in (1, 3, 5, 6) else 0

    row["npart"] = float(st.session_state["sim_npart"])
    row["npart_is_missing"] = 0
    has_inst_target = bool(
        st.session_state["sim_cgov"]
        or st.session_state["sim_rgov"]
        or st.session_state["sim_dhet_mention"]
    )
    is_edu_op = int(st.session_state["sim_edu_actor"])
    row["cgovtarget"] = int(st.session_state["sim_cgov"])
    row["rgovtarget"] = int(st.session_state["sim_rgov"])
    row["any_gov_target"] = int(st.session_state["sim_cgov"] or st.session_state["sim_rgov"])
    row["actor_slot_count"] = 2 if (is_edu_op and has_inst_target) else 1
    row["has_multi_actor"] = 1 if (is_edu_op and has_inst_target) else 0

    # Issue 7 (Education)
    for i in range(1, 15):
        row[f"issue1_{i}"] = 1 if i == 7 else 0
    row["issue_count"] = 1

    # Historical past-only momentum
    loc_n = int(st.session_state["sim_hist_loc_n"])
    loc_r = float(st.session_state["sim_hist_loc_rate"])
    nat_n = int(st.session_state["sim_hist_nat_90d"])
    row["hist_loc_events_all_prior"] = loc_n
    row["hist_loc_events_365d"] = min(loc_n, 8)
    row["hist_loc_esc_count_all_prior"] = int(round(loc_n * loc_r))
    row["hist_loc_esc_count_365d"] = int(round(min(loc_n, 8) * loc_r))
    row["hist_loc_esc_rate_all_prior"] = loc_r
    row["hist_loc_esc_rate_365d"] = loc_r
    row["hist_loc_has_prior"] = 1 if loc_n > 0 else 0
    row["hist_loc_days_since_last_event"] = 7.0 if loc_r > 0 else (90.0 if loc_n > 0 else 180.0)
    row["hist_loc_days_since_last_esc"] = 14.0 if (loc_n > 0 and loc_r > 0) else 365.0

    row["hist_nat_events_90d"] = nat_n
    row["hist_nat_events_30d"] = max(1, nat_n // 3)
    row["hist_nat_events_365d"] = nat_n * 3
    row["hist_nat_esc_count_90d"] = int(round(nat_n * max(0.08, loc_r * 0.7)))
    row["hist_nat_esc_rate_90d"] = max(0.08, loc_r * 0.7)
    row["hist_nat_has_prior_90d"] = 1 if nat_n > 0 else 0
    row["hist_etype_events_365d"] = 12
    row["hist_etype_esc_rate_365d"] = max(0.08, loc_r * 0.85)
    row["hist_issue1_events_365d"] = 6
    row["hist_issue1_esc_rate_365d"] = max(0.08, loc_r)

    # SCAD-OPs domain context (Domain 09 Education)
    row["has_ops_match"] = 1
    row["is_post_ops_2017"] = 0
    row["ops_coherence_is_missing"] = 0
    row["ops_dom09_any"] = is_edu_op
    row["ops_dom09_actor"] = is_edu_op
    row["ops_dom09_target"] = 1 if (is_edu_op and has_inst_target) else 0
    row["ops_dom09_any_cnt"] = (2 if has_inst_target else 1) if is_edu_op else 0
    row["ops_actor_mean_coherence"] = 1.0 if (is_edu_op and etype_val in (1, 5, 6)) else 0.0
    row["ops_target_mean_coherence"] = 1.0 if (is_edu_op and has_inst_target) else 0.0
    row["ops_any_coherent"] = 1 if (is_edu_op and (etype_val in (1, 5, 6) or has_inst_target)) else 0
    row["ops_total_org_count"] = (3 if has_inst_target else 1) if is_edu_op else 1
    row["ops_total_domain_mentions"] = (3 if has_inst_target else 1) if is_edu_op else 1

    # Non-leaking DHET provincial context
    unique_pset = dhet_df[["institution_code", "sector_type", "province"]].drop_duplicates()
    u_cnt = int((unique_pset["province"].eq(prov) & unique_pset["sector_type"].eq("University")).sum())
    t_cnt = int((unique_pset["province"].eq(prov) & unique_pset["sector_type"].eq("TVET")).sum())
    prior_prov_dmg = float(dhet_df.loc[dhet_df["province"] == prov, "damage_cost_zar"].sum())
    row["dhet_prov_univ_count"] = u_cnt
    row["dhet_prov_tvet_count"] = t_cnt
    row["dhet_prov_total_pset_count"] = u_cnt + t_cnt
    row["dhet_prior_disclosed_prov_damage_zar"] = prior_prov_dmg
    row["dhet_prior_disclosed_prov_damage_log1p"] = float(np.log1p(prior_prov_dmg))
    row["dhet_has_prior_prov_disclosure"] = 1 if prior_prov_dmg > 0 else 0
    row["scad_actor_target_loc_mentions_dhet_inst"] = int(st.session_state["sim_dhet_mention"])

    return row[scad_cols], prov, lat, lon


def _score_acled_context(prov: str, lat: float, lon: float) -> float:
    """Compute complementary regional violent-riot probability from acled_riot_pipeline.joblib."""
    acled_pipe, acled_cols = load_acled_pipeline()
    acled_df = load_features_acled()
    row = acled_df[acled_cols].median(numeric_only=True).to_frame().T.copy()

    cal_map = {
        "Registration (Jan–Feb)": (2, 1, 1, 0, 0, 0),
        "NSFAS Windows (Feb/Mar/Aug)": (3, 0, 1, 0, 0, 0),
        "Mid-Year Exams (May–Jun)": (5, 0, 0, 1, 0, 0),
        "Final Exams (Oct–Nov)": (10, 0, 0, 0, 1, 0),
        "Academic Breaks (Jul/Dec)": (7, 0, 0, 0, 0, 1),
    }
    mo, is_reg, is_nsfas, is_mid, is_fin, is_brk = cal_map[st.session_state["sim_cal"]]
    row["event_year"] = 2025
    row["event_month"] = mo
    row["event_quarter"] = (mo - 1) // 3 + 1
    row["sa_is_registration_window"] = is_reg
    row["sa_is_nsfas_window"] = is_nsfas
    row["sa_is_midyear_exam"] = is_mid
    row["sa_is_final_exam"] = is_fin
    row["sa_is_academic_break"] = is_brk
    row["latitude"] = lat
    row["longitude"] = lon
    for c in [col for col in acled_cols if col.startswith("prov_")]:
        slug = prov.lower().replace(" ", "_").replace("-", "_")
        row[c] = 1 if c == f"prov_{slug}" else 0
    row["acled_hist_loc_riot_rate_365d"] = float(st.session_state["sim_hist_loc_rate"])
    row["acled_hist_loc_events_365d"] = int(st.session_state["sim_hist_loc_n"])
    row["acled_hist_loc_events_all_prior"] = max(int(st.session_state["sim_hist_loc_n"]), 2)
    row["acled_hist_prov_events_90d"] = int(st.session_state["sim_hist_nat_90d"])
    return float(acled_pipe.predict_proba(row[acled_cols])[:, 1][0])


def render() -> None:
    """Render Page 3: Option 3 Live Campus Escalation Early-Warning Simulator."""
    _init_simulator_state()
    scad_df = load_features_scad()
    dhet_df = load_dhet_clean()
    metrics_df = load_model_metrics()
    scad_pipe, scad_cols = load_scad_pipeline()

    render_hero(
        eyebrow="Option 3 • Non-Securitised Early-Warning & Joint Mediation",
        title="Live Campus Escalation Early-Warning Simulator",
        subtitle=(
            "Scores pre-incident protest escalation risk using the live refitted SCAD Random Forest "
            "pipeline and regional ACLED LightGBM context, explains key drivers with live SHAP values, "
            "and generates a 4-party Section 17 mediation playbook."
        ),
    )

    st.markdown("#### Quick Judge Demo Presets")
    st.caption(
        "Judge Walkthrough: Click presets 3 → 2 → 1 to see how escalation risk, "
        "local SHAP drivers, and 4-party mediation actions shift in real time."
    )
    b1, b2, b3 = st.columns(3)
    with b1:
        st.button(
            ":material/warning: " + PRESETS["cput_97m"]["label"],
            width="stretch",
            key="btn_preset_cput",
            on_click=_apply_preset,
            args=("cput_97m",),
        )
    with b2:
        st.button(
            ":material/account_balance: " + PRESETS["nsfas_bottleneck"]["label"],
            width="stretch",
            key="btn_preset_nsfas",
            on_click=_apply_preset,
            args=("nsfas_bottleneck",),
        )
    with b3:
        st.button(
            ":material/verified: " + PRESETS["routine_demo"]["label"],
            width="stretch",
            key="btn_preset_routine",
            on_click=_apply_preset,
            args=("routine_demo",),
        )

    st.divider()
    ctrl_col, res_col = st.columns([1.0, 1.4], gap="large")

    inst_options = sorted(INSTITUTION_GEO_LOOKUP.keys())
    with ctrl_col:
        st.markdown("#### Scenario Configuration")
        st.selectbox("Institution (DHET standardised code)", inst_options, key="sim_inst")
        st.selectbox(
            "South African academic calendar window",
            [
                "Registration (Jan–Feb)",
                "NSFAS Windows (Feb/Mar/Aug)",
                "Mid-Year Exams (May–Jun)",
                "Final Exams (Oct–Nov)",
                "Academic Breaks (Jul/Dec)",
            ],
            key="sim_cal",
        )
        st.selectbox("Action / protest structure (SCAD etype)", list(ETYPE_MAP.keys()), key="sim_etype")
        st.slider("Prior local escalation rate (past < event date)", 0.0, 1.0, step=0.05, key="sim_hist_loc_rate")
        ew_thresh = st.slider(
            "Early-warning sensitivity threshold (default 0.30)",
            min_value=0.20,
            max_value=0.50,
            value=0.30,
            step=0.05,
            key="sim_thresh",
        )

        with st.expander("Advanced Scenario Parameters", expanded=False):
            st.selectbox(
                "Categorical locality type (locnum — not a count)",
                options=list(LOCNUM_CATEGORIES.keys()),
                format_func=lambda k: LOCNUM_CATEGORIES[k],
                key="sim_locnum",
            )
            st.slider(
                "Participant magnitude tier (SCAD npart: 1 = <10, 4 = 1 001–10 000, 7 = >1M)",
                1,
                7,
                key="sim_npart",
            )
            st.checkbox("National gov / DHET / NSFAS target", key="sim_cgov")
            st.checkbox("Regional / municipal gov target", key="sim_rgov")
            st.checkbox("OP Domain 09 (Education) actors", key="sim_edu_actor")
            st.checkbox("Known DHET institution named", key="sim_dhet_mention")
            st.slider("Prior local protest count (past events at campus/city)", 0, 30, key="sim_hist_loc_n")
            st.slider("National protest momentum (past 90 days)", 0, 40, key="sim_hist_nat_90d")

    # Run live inference
    scenario_row, prov, lat, lon = _build_scad_scenario_row(scad_df, scad_cols, dhet_df)
    scad_prob = float(scad_pipe.predict_proba(scenario_row)[:, 1][0])
    acled_riot_prob = _score_acled_context(prov, lat, lon)

    if scad_prob >= max(ew_thresh + 0.20, 0.50):
        tier_label = "Critical Early-Warning Alert"
        callout_var = "critical"
        lead_class = "lead-critical"
        lead_text = "Recommended Response Lead Time: Immediate (≤24 h) — Executive & Insurer Risk-Mitigation Desk"
    elif scad_prob >= ew_thresh:
        tier_label = "Elevated Risk — Proactive Mediation Triggered"
        callout_var = "warn"
        lead_class = "lead-elevated"
        lead_text = "Recommended Response Lead Time: Proactive (24–48 h) — Joint SRC–DHET–NSFAS Mediation"
    else:
        tier_label = "Low Risk — Routine Monitoring"
        callout_var = "good"
        lead_class = "lead-low"
        lead_text = "Recommended Response Lead Time: Routine — Standard Campus Liaison & Monitoring"

    # Lookup live CV performance at active threshold
    th_row = metrics_df[
        (metrics_df["track"] == "Track_A_SCAD")
        & (metrics_df["eval_scope"] == "oof_threshold_sensitivity")
        & (metrics_df["model"] == "RandomForest")
        & (metrics_df["threshold"].round(2) == round(ew_thresh, 2))
    ]
    if len(th_row) > 0:
        rec_val = float(th_row["recall_mean"].iloc[0]) * 100
        prec_val = float(th_row["precision_mean"].iloc[0]) * 100
        f1_val = float(th_row["f1_mean"].iloc[0]) * 100
        thresh_caption = (
            f"At threshold **{ew_thresh:.2f}**, 5-fold OOF SCAD RandomForest delivers "
            f"**{fmt_pct(rec_val)} Recall**, **{fmt_pct(prec_val)} Precision**, and **{fmt_pct(f1_val)} F1-score**."
        )
    else:
        thresh_caption = f"Active early-warning threshold: {ew_thresh:.2f}."

    with res_col:
        st.markdown("#### Live Risk Assessment & Threshold Sensitivity")
        st.markdown(
            f"**Institution:** `{st.session_state['sim_inst']}` ({prov}) &nbsp;&nbsp; {risk_badge_html(tier_label)}",
            unsafe_allow_html=True,
        )
        st.html(f'<div class="cs-lead-banner {lead_class}">{html.escape(lead_text)}</div>')
        st.caption(thresh_caption)

        g1, g2 = st.columns([1.45, 1.0])
        with g1:
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=round(scad_prob * 100, 1),
                    number={"suffix": "%", "font": {"size": 34, "color": NAVY}},
                    delta={"reference": round(ew_thresh * 100, 1), "increasing": {"color": CRITICAL_RED}, "decreasing": {"color": LOW_GREEN}},
                    title={"text": "SCAD Escalation Probability", "font": {"size": 14, "color": NAVY}},
                    gauge={
                        "axis": {
                            "range": [0, 100],
                            "tickvals": [0, 20, 40, 60, 80, 100],
                            "tickfont": {"size": 11},
                        },
                        "bar": {"color": CRITICAL_RED if scad_prob >= ew_thresh else LOW_GREEN},
                        "steps": [
                            {"range": [0, ew_thresh * 100], "color": "#ECFDF5"},
                            {"range": [ew_thresh * 100, max(ew_thresh * 100 + 20, 50)], "color": "#FFFBEB"},
                            {"range": [max(ew_thresh * 100 + 20, 50), 100], "color": "#FEF2F2"},
                        ],
                        "threshold": {"line": {"color": NAVY, "width": 3}, "thickness": 0.8, "value": ew_thresh * 100},
                    },
                )
            )
            fig_gauge.update_layout(height=255, margin=dict(l=34, r=46, t=44, b=14), paper_bgcolor="#FFFFFF")
            st.plotly_chart(
                fig_gauge,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt="Gauge displaying SCAD escalation probability against early-warning threshold",
            )

        with g2:
            st.metric("ACLED Regional Riot", fmt_pct(acled_riot_prob * 100), help="Complementary LightGBM violent-riot probability using provincial & calendar context.")
            prov_dmg = float(dhet_df.loc[dhet_df["province"] == prov, "damage_cost_zar"].sum())
            prov_abbr = PROV_ABBR.get(prov, prov[:4].upper())
            st.metric(
                f"DHET Loss ({prov_abbr})",
                fmt_zar_compact(prov_dmg),
                help=f"{prov} verified cumulative DHET & SA News disclosures (1994–2021): {fmt_zar(prov_dmg, 2)}.",
            )
            st.metric("Active Threshold", f"{ew_thresh:.2f}", delta="Early-Warning Mode" if ew_thresh <= 0.35 else "Standard Mode")

        # Live Local SHAP Chart
        local_shap = compute_single_row_shap(scenario_row)
        top_pos = local_shap[local_shap["shap_value"] > 0].head(6)
        top_neg = local_shap[local_shap["shap_value"] < 0].head(4)
        local_plot_df = pd.concat([top_pos, top_neg], ignore_index=True).sort_values("shap_value", ascending=True)
        local_plot_df["friendly"] = local_plot_df["feature"].map(friendly_feature_name)

        fig_shap = go.Figure(
            go.Bar(
                x=local_plot_df["shap_value"],
                y=[f"{r['friendly']} ({r['feature_value']:.2f})" for _, r in local_plot_df.iterrows()],
                orientation="h",
                marker_color=[CRITICAL_RED if v > 0 else LOW_GREEN for v in local_plot_df["shap_value"]],
                text=[f"{v:+.3f}" for v in local_plot_df["shap_value"]],
                textposition="outside",
                cliponaxis=False,
                customdata=np.column_stack(
                    [local_plot_df["friendly"], local_plot_df["feature"], local_plot_df["feature_value"]]
                ),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Feature slug: %{customdata[1]}<br>"
                    "Scenario value: %{customdata[2]:.2f}<br>"
                    "SHAP shift: %{x:+.4f}<extra></extra>"
                ),
            )
        )
        fig_shap.add_vline(x=0, line_color="#94A3B8", line_width=1)
        apply_plotly_theme(fig_shap, height=325, title="Live Local SHAP Drivers (Up / Down Shift)", legend_bottom=False)
        fig_shap.update_layout(showlegend=False, margin=dict(l=195, r=52, t=54, b=48))
        max_abs = max(float(local_plot_df["abs_shap"].max()), 0.02)
        fig_shap.update_xaxes(range=[-max_abs * 1.92, max_abs * 1.65], title="SHAP shift in P(escalation)")
        st.plotly_chart(
            fig_shap,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Diverging bar chart of live local SHAP drivers for the active scenario",
        )
        st.caption("Pre-event SHAP attributions reflect statistical associations (non-causal) with zero post-event leakage.")

    # Dynamic 4-Party Non-Securitised Playbook
    st.markdown("### 4-Party Non-Securitised Early-Intervention Playbook")
    if callout_var == "critical":
        actions = {
            "University / TVET Management": "Convene emergency executive-SRC resolution table within 24 hours; deploy mobile NSFAS/registration clearance desks and pause non-essential punitive evictions.",
            "Student Representative Council (SRC)": "Activate trained peaceful-assembly marshals; circulate verified mediation updates and protect academic/residence infrastructure from opportunists.",
            "Sasria SOC Ltd": "Trigger rapid-response prevention grant for fire-suppression readiness, temporary perimeter lighting, and independent conflict-mediation facilitation.",
            "Students & Campus Community": "Exercise Section 17 peaceful assembly rights away from laboratories and residences; report external criminal opportunism via neutral campus safety channels.",
        }
    elif callout_var == "warn":
        actions = {
            "University / TVET Management": "Open proactive 48-hour grievance clinic on accommodation, registration holds, or allowance delays; publish written turnaround timelines.",
            "Student Representative Council (SRC)": "Submit itemised student memorandum before mass mobilisation; designate liaison marshals for scheduled marches.",
            "Sasria SOC Ltd": "Notify institutional risk liaison to verify fire-safety equipment readiness and offer neutral dialogue facilitation resources.",
            "Students & Campus Community": "Share CampusShield opportunity-cost briefings highlighting how preserved budgets fund additional residence beds and bursaries.",
        }
    else:
        actions = {
            "University / TVET Management": "Maintain routine stakeholder communication and confirm registration/NSFAS query desks remain responsive.",
            "Student Representative Council (SRC)": "Coordinate peaceful campus engagement logistics with student affairs under Section 17 guidelines.",
            "Sasria SOC Ltd": "Log baseline monitoring observation; no emergency prevention intervention required.",
            "Students & Campus Community": "Continue normal academic operations and constructive campus dialogue.",
        }

    ac1, ac2, ac3, ac4 = st.columns(4)
    for col_widget, (party, txt) in zip([ac1, ac2, ac3, ac4], actions.items()):
        with col_widget:
            with st.container(border=True, height="stretch"):
                st.markdown(f"**{party}**")
                st.write(txt)

    # Option 3 -> Option 4 Mediation-to-Impact Bridge
    ref_crisis_zar = 9_700_000.0
    beds_saved = int(ref_crisis_zar // 250_000)
    bursaries_saved = int(ref_crisis_zar // 95_000)
    labs_saved = ref_crisis_zar / 1_200_000
    b_left, b_right = st.columns([2.5, 1.0], vertical_alignment="center")
    with b_left:
        render_callout(
            title="Option 3 → Option 4 Impact Bridge: What Early Mediation Protects",
            body=(
                f"Preventing a single CPUT-scale crisis (R9 700 000.00 benchmark) preserves {fmt_int(beds_saved)} "
                f"new residence beds (@ R250k), {fmt_int(bursaries_saved)} annual bursaries (@ R95k), or "
                f"{labs_saved:.1f} equipped computer labs (@ R1.2M). Verified cumulative DHET losses in {prov} "
                f"total {fmt_zar(prov_dmg, 2)}."
            ),
            variant="good",
        )
    with b_right:
        nav_pages = st.session_state.get("_nav_pages", {})
        if "awareness" in nav_pages:
            st.page_link(
                nav_pages["awareness"],
                label="Open Option 4 Awareness Calculator",
                icon=":material/calculate:",
                width="stretch",
            )

    # Downloadable Joint Early-Intervention Action Brief
    sast_now = datetime.now(timezone(timedelta(hours=2))).strftime("%Y-%m-%d %H:%M SAST")
    top_drivers_md = "\n".join(
        f"- **{r['friendly']}** (`{r['feature']}` = `{r['feature_value']:.2f}`, SHAP `{r['shap_value']:+.4f}`)"
        for _, r in local_plot_df.sort_values("abs_shap", ascending=False).head(8).iterrows()
    )
    brief_md = (
        f"# CampusShield SA — Joint Early-Intervention Action Brief\n\n"
        f"- **Generated:** {sast_now}\n"
        f"- **Institution:** {st.session_state['sim_inst']} ({prov})\n"
        f"- **Academic Window:** {st.session_state['sim_cal']}\n"
        f"- **Scenario Type:** {st.session_state['sim_etype']} | **Locality:** {LOCNUM_CATEGORIES[int(st.session_state['sim_locnum'])]}\n"
        f"- **SCAD Escalation Probability:** {fmt_pct(scad_prob * 100)} (Threshold: {ew_thresh:.2f} -> **{tier_label}**)\n"
        f"- **Lead-Time Action Window:** {lead_text.replace('Recommended Response Lead Time: ', '')}\n"
        f"- **Regional ACLED Riot Context:** {fmt_pct(acled_riot_prob * 100)} | **Provincial DHET Exposure ({prov_abbr}):** {fmt_zar(prov_dmg, 2)}\n\n"
        f"## Top Pre-Event Associative SHAP Signals (Non-Causal)\n{top_drivers_md}\n\n"
        f"## 4-Party Non-Securitised Mediation Actions (Section 17 Compliant)\n"
        + "\n".join(f"- **{k}:** {v}" for k, v in actions.items())
        + "\n\n## Student Resource Preservation Context (Option 4 Reference)\n"
        + f"- Avoiding one R9 700 000.00 campus crisis preserves {beds_saved} residence beds, {bursaries_saved} annual bursaries, or {labs_saved:.1f} computer labs.\n"
        + "\n> *Governance Note: Outputs reflect statistical pre-event associations (non-causal) with zero post-event leakage and support non-securitised mediation and friction relief only — never student surveillance, profiling, or restrictions on peaceful assembly.*\n"
    )
    st.download_button(
        label=":material/download: Download Joint Early-Intervention Action Brief (Markdown)",
        data=brief_md,
        file_name=f"campusshield_action_brief_{st.session_state['sim_inst'].lower()}.md",
        mime="text/markdown",
        width="content",
        key="p3_download_brief",
    )

    render_callout(
        title="Early-Warning Calibration Guardrail",
        body=(
            "At the 0.30 early-warning threshold, the SCAD Random Forest model captures 73.8% of all "
            "escalations (88.2% on OP Domain 09 Education) so mediation teams rarely miss high-risk events. "
            "Because screening precision is moderate, every alert mandates human verification and supportive "
            "engagement rather than punitive action."
        ),
        variant="info",
    )
