"""Page 6 — Track C: Sasria Supplementary Synthetic Sandbox (Strictly Separated)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.theme import (
    ACCENT_BLUE,
    CRITICAL_RED,
    ELEVATED_AMBER,
    ERROR_BAR_STYLE,
    LOW_GREEN,
    NAVY,
    PLOTLY_CONFIG,
    apply_plotly_theme,
    fmt_int,
    fmt_pct,
    fmt_zar,
    friendly_feature_name,
    render_callout,
    render_hero,
    render_kpi_card,
)

MAIN_DIR = Path(__file__).resolve().parents[2]
PROC_SUPP_DIR = MAIN_DIR / "01_Data" / "02_Processed" / "Sasria_Supplementary"
MODELS_SUPP_DIR = MAIN_DIR / "03_Models" / "Sasria_Supplementary"


@st.cache_data(show_spinner=False)
def _load_track_c_csv(directory: str, filename: str, mtime: float) -> pd.DataFrame:
    return pd.read_csv(Path(directory) / filename, low_memory=False)


def _read_supp(folder: Path, filename: str) -> pd.DataFrame:
    p = folder / filename
    if not p.exists():
        st.warning(
            f"Track C supplementary artefact `{filename}` was not found under `{folder.name}/`. "
            "Run `05_sasria_supplementary_eda.ipynb` and `06_sasria_supplementary_modelling.ipynb` "
            "or sync the `Sasria_Supplementary/` folder to enable Page 6."
        )
        st.stop()
    return _load_track_c_csv(str(folder), filename, p.stat().st_mtime).copy()


def render() -> None:
    """Render Page 6: Track C Sponsor Supplementary Synthetic Simulation."""
    render_hero(
        eyebrow="Track C • Sponsor Supplementary Synthetic Sandbox (synthetic_data = True)",
        title="Sasria Supplementary Operational, Mediation & Awareness Simulation",
        subtitle=(
            "Separate stress-test sandbox built on the sponsor's supplementary simulation package "
            "(21 600 campus-months, 25 000 incidents, 30 000 claim lines, 100 000 awareness surveys, "
            "and 150 000 streamed grievances) using real university/campus labels."
        ),
    )

    render_callout(
        title="Sponsor Supplementary Synthetic Simulation (Track C) — Strictly Separated from Empirical SCAD, ACLED & DHET Findings",
        body=(
            "All operational, incident, claim, grievance, and survey figures on this page carry synthetic_data = True "
            "and are strictly isolated from Track A (SCAD 1 133 events), Track B (ACLED 22 109 events), and verified DHET "
            "disclosures (R345 781 504.97). Real historical Sasria macro context per Student Datathon Brief.pdf: 582 student-unrest "
            "claims totalling ~R1.34 billion across 2011/12–2025/26, peaking at ~R335.6 million (2016/17) and ~R425.6 million (2025/26)."
        ),
        variant="warn",
    )

    audit_df = _read_supp(PROC_SUPP_DIR, "track_c_data_audit_summary.csv")
    ops_df = _read_supp(PROC_SUPP_DIR, "track_c_ops_academic_period_summary.csv")
    med_df = _read_supp(PROC_SUPP_DIR, "track_c_incident_mediation_summary.csv")
    claims_asset = _read_supp(PROC_SUPP_DIR, "track_c_claims_asset_summary.csv")
    claims_status = _read_supp(PROC_SUPP_DIR, "track_c_claims_status_summary.csv")
    sur_aware = _read_supp(PROC_SUPP_DIR, "track_c_survey_awareness_summary.csv")
    sur_ch = _read_supp(PROC_SUPP_DIR, "track_c_survey_channel_summary.csv")
    grv_sum = _read_supp(PROC_SUPP_DIR, "track_c_grievances_streamed_summary.csv")

    cv_metrics = _read_supp(MODELS_SUPP_DIR, "track_c_model_comparison_metrics.csv")
    shap_top = _read_supp(MODELS_SUPP_DIR, "track_c_shap_top_features.csv")
    manifest_c = _read_supp(MODELS_SUPP_DIR, "track_c_feature_manifest.csv")

    inc_n = int(audit_df.loc[audit_df["Dataset"] == "protest_incidents.csv", "Clean Unique Rows"].iloc[0])
    cl_n = int(audit_df.loc[audit_df["Dataset"] == "sasria_claims.csv", "Clean Unique Rows"].iloc[0])
    sur_n = int(audit_df.loc[audit_df["Dataset"] == "student_awareness_survey.csv", "Clean Unique Rows"].iloc[0])
    grv_n = int(audit_df.loc[audit_df["Dataset"] == "student_grievances.jsonl", "Clean Unique Rows"].iloc[0])

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Simulated Incidents", fmt_int(inc_n), "Unique synthetic protest events across 120 campuses", accent="navy")
    with k2:
        render_kpi_card("Simulated Claim Lines", fmt_int(cl_n), "Deduplicated asset-level claim lines (synthetic portfolio)", accent="red")
    with k3:
        render_kpi_card("Survey Responses", fmt_int(sur_n), "Cross-sectional student awareness & trust responses", accent="blue")
    with k4:
        render_kpi_card("Streamed Grievances", fmt_int(grv_n), "Unique grievance records streamed from 232 MB JSONL", accent="amber")

    tab_ops, tab_aware, tab_model = st.tabs([
        "Operational Stress & Mediation",
        "Student Awareness & Channels",
        "Track C Model & SHAP Audit",
    ])

    with tab_ops:
        c1, c2 = st.columns(2)
        with c1:
            period_order = ["Registration", "Lectures", "Examinations", "Recess"]
            ops_p = ops_df.set_index("academic_period").reindex(period_order).reset_index()
            fig_ops = go.Figure()
            fig_ops.add_trace(go.Bar(x=ops_p["academic_period"], y=ops_p["mean_funding_delays"], name="Funding Delays (Students)", marker_color=NAVY))
            fig_ops.add_trace(go.Bar(x=ops_p["academic_period"], y=ops_p["mean_excluded_students"], name="Financially Excluded", marker_color=CRITICAL_RED))
            fig_ops.update_layout(barmode="group")
            apply_plotly_theme(fig_ops, height=400, title="Campus Funding & Exclusion Stress / Month")
            fig_ops.update_yaxes(title="Mean Students / Month")
            st.plotly_chart(fig_ops, width="stretch", config=PLOTLY_CONFIG, alt="Bar chart of synthetic operational stress triggers by academic period")

        with c2:
            med_x = [
                str(lbl).replace("Formal Mediation Conducted", "Formal Mediation<br>Conducted")
                .replace("Prior Engagement Only", "Prior Engagement<br>Only")
                .replace("No Prior Engagement / Mediation", "No Engagement /<br>Mediation")
                for lbl in med_df["mediation_pathway"]
            ]
            fig_med = go.Figure()
            fig_med.add_trace(go.Bar(x=med_x, y=med_df["damage_rate_pct"], name="Property Damage (%)", marker_color=CRITICAL_RED))
            fig_med.add_trace(go.Bar(x=med_x, y=med_df["disruption_rate_pct"], name="Academic Disruption (%)", marker_color=ELEVATED_AMBER))
            fig_med.update_layout(barmode="group")
            apply_plotly_theme(fig_med, height=400, title="Simulated Damage & Disruption by Dialogue Pathway")
            fig_med.update_layout(margin=dict(l=52, r=24, t=64, b=96), legend=dict(orientation="h", yanchor="top", y=-0.28, xanchor="center", x=0.5, title_text=""))
            fig_med.update_xaxes(tickangle=0)
            fig_med.update_yaxes(title="Rate (%)", range=[0, 62])
            st.plotly_chart(fig_med, width="stretch", config=PLOTLY_CONFIG, alt="Grouped bar chart comparing formal mediation against no prior engagement")

        st.markdown("#### Simulated Sasria Claim Lines by Asset Category & Status")
        ca_col, cs_col = st.columns([1.25, 1.0])
        with ca_col:
            ca_plot = claims_asset.sort_values("total_incurred_zar", ascending=True)
            fig_ca = px.bar(
                ca_plot,
                x=ca_plot["total_incurred_zar"] / 1e9,
                y="asset_category",
                orientation="h",
                text=[f"R{v/1e9:.2f}B ({d:.1f}d)" for v, d in zip(ca_plot["total_incurred_zar"], ca_plot["mean_restoration_days"])],
                color_discrete_sequence=[CRITICAL_RED],
            )
            fig_ca.update_traces(textposition="outside", cliponaxis=False)
            apply_plotly_theme(fig_ca, height=340, title="Incurred Loss & Mean Restoration Days", legend_bottom=False)
            fig_ca.update_layout(showlegend=False, margin=dict(l=110, r=76, t=56, b=46))
            fig_ca.update_xaxes(range=[0, float((ca_plot["total_incurred_zar"] / 1e9).max()) * 1.38], title="Simulated Incurred Loss (R Billions)")
            fig_ca.update_yaxes(title="", categoryorder="total ascending")
            st.plotly_chart(fig_ca, width="stretch", config=PLOTLY_CONFIG, alt="Horizontal bar chart of simulated claim losses by asset category")

        with cs_col:
            st.markdown("**Claim Status Distribution & Streamed Grievance Stakeholders**")
            cs_disp = claims_status.copy()
            for col in cs_disp.columns:
                if col.endswith("_zar") and pd.api.types.is_numeric_dtype(cs_disp[col]):
                    cs_disp[col] = cs_disp[col].map(lambda v: fmt_zar(float(v), 2))
            cs_disp.columns = [c.replace("_", " ").title() for c in cs_disp.columns]
            st.dataframe(cs_disp, width="stretch", hide_index=True)
            grv_disp = grv_sum[grv_sum["metric_group"] == "stakeholder"][["label", "count"]].copy()
            grv_disp.columns = ["Stakeholder", "Grievances"]
            st.dataframe(grv_disp, width="stretch", hide_index=True)

    with tab_aware:
        aware_map = dict(zip(sur_aware["Metric"], sur_aware["Value"]))
        a1, a2, a3, a4 = st.columns(4)
        with a1:
            render_kpi_card("Aware of Sasria", fmt_pct(aware_map["Aware of Sasria (%)"]), f"Aware of Sasria role: {fmt_pct(aware_map['Aware of Sasria Role (%)'])}", accent="navy")
        with a2:
            render_kpi_card("Protest Rights Score", f"{aware_map['Mean Protest Rights Knowledge (0–10)']:.2f} / 10", "Section 17 protest-rights baseline", accent="blue")
        with a3:
            render_kpi_card("Trust in SRC", f"{aware_map['Mean Trust in SRC (1–5)']:.2f} / 5", f"Trust in Management: {aware_map['Mean Trust in Management (1–5)']:.2f} / 5", accent="green")
        with a4:
            render_kpi_card("Dialogue Willingness", fmt_pct(aware_map["Willing to Participate in Dialogue (%)"]), f"Academic awareness: {fmt_pct(aware_map['Academic Impact Awareness (%)'])}", accent="amber")

        ch_plot = sur_ch.sort_values("respondents", ascending=True)
        fig_ch = px.bar(
            ch_plot,
            x="respondents",
            y="preferred_communication_channel",
            orientation="h",
            text=[f"{fmt_int(v)} ({v / sur_n * 100:.1f}%)" for v in ch_plot["respondents"]],
            color_discrete_sequence=[NAVY],
        )
        fig_ch.update_traces(textposition="outside", cliponaxis=False)
        apply_plotly_theme(fig_ch, height=360, title="Preferred Student Communication Channels (n = 100 000 Synthetic Responses)", legend_bottom=False)
        fig_ch.update_layout(showlegend=False, margin=dict(l=140, r=76, t=60, b=48))
        fig_ch.update_xaxes(range=[0, float(ch_plot["respondents"].max()) * 1.28], title="Survey Respondents")
        fig_ch.update_yaxes(title="", categoryorder="total ascending")
        st.plotly_chart(fig_ch, width="stretch", config=PLOTLY_CONFIG, alt="Horizontal bar chart of preferred student communication channels")

        st.markdown("**Full Synthetic Student Awareness Benchmark Table**")
        st.dataframe(sur_aware, width="stretch", hide_index=True)

    with tab_model:
        thresh_c = st.segmented_control(
            "Track C evaluation threshold",
            options=[0.30, 0.50],
            format_func=lambda v: "0.30 (Early-Warning)" if v == 0.30 else "0.50 (Default)",
            default=0.30,
            key="p6_thresh",
        )
        if thresh_c is None:
            thresh_c = 0.30

        cv_sub = cv_metrics[cv_metrics["threshold"].round(2) == round(thresh_c, 2)].copy()
        metric_cols = [
            ("recall_mean", "recall_std", "Recall"),
            ("pr_auc_mean", "pr_auc_std", "PR-AUC"),
            ("roc_auc_mean", "roc_auc_std", "ROC-AUC"),
            ("f1_mean", "f1_std", "F1-score"),
            ("precision_mean", "precision_std", "Precision"),
        ]
        fig_cv = go.Figure()
        model_colours = {"LogisticRegression": "#64748B", "RandomForest": NAVY, "LightGBM": ACCENT_BLUE}
        for _, row in cv_sub.iterrows():
            m_nm = row["model"]
            stds_c = [float(row[sc]) for _, sc, _ in metric_cols]
            fig_cv.add_trace(
                go.Bar(
                    name=m_nm,
                    x=[lbl for _, _, lbl in metric_cols],
                    y=[float(row[mc]) for mc, _, _ in metric_cols],
                    error_y=dict(type="data", array=stds_c, visible=True, **ERROR_BAR_STYLE),
                    marker_color=model_colours.get(m_nm, NAVY),
                    customdata=stds_c,
                    hovertemplate="<b>" + m_nm + "</b><br>%{x}: %{y:.3f} ± %{customdata:.3f} std<extra></extra>",
                )
            )
        fig_cv.update_layout(barmode="group")
        apply_plotly_theme(fig_cv, height=390, title=f"Track C 5-Fold CV — Simulated Damage (Cutoff {thresh_c:.2f})")
        fig_cv.update_yaxes(range=[0, 1.08], title="Score (Mean ± 1 Std)")
        st.plotly_chart(fig_cv, width="stretch", config=PLOTLY_CONFIG, alt="Grouped bar chart of Track C 5-fold CV metrics")
        st.caption("Synthetic simulation benchmark (synthetic_data = True; non-causal associations isolated from empirical models).")

        st.markdown("**Track C 5-Fold Stratified CV Metrics (Synthetic Benchmark)**")
        st.dataframe(
            cv_metrics,
            width="stretch",
            hide_index=True,
            column_config={
                "model": st.column_config.TextColumn("Model"),
                "threshold": st.column_config.NumberColumn("Cutoff", format="%.2f", width="small"),
                "recall_mean": st.column_config.NumberColumn("Recall", format="%.3f", width="small"),
                "recall_std": st.column_config.NumberColumn("± Std", format="%.3f", width="small"),
                "pr_auc_mean": st.column_config.NumberColumn("PR-AUC", format="%.3f", width="small"),
                "roc_auc_mean": st.column_config.NumberColumn("ROC-AUC", format="%.3f", width="small"),
                "f1_mean": st.column_config.NumberColumn("F1", format="%.3f", width="small"),
                "precision_mean": st.column_config.NumberColumn("Precision", format="%.3f", width="small"),
            },
        )

        top15_c = shap_top.head(15).copy()
        top15_c["friendly_feature"] = top15_c["feature"].map(friendly_feature_name)
        fig_sh = px.bar(
            top15_c,
            x="mean_abs_shap",
            y="friendly_feature",
            orientation="h",
            text=[f"{v:.4f}" for v in top15_c["mean_abs_shap"]],
            color_discrete_sequence=[NAVY],
            hover_data={"feature": True, "friendly_feature": False, "mean_abs_shap": ":.4f"},
        )
        fig_sh.update_traces(textposition="outside", cliponaxis=False)
        apply_plotly_theme(fig_sh, height=460, title="Track C Top-15 Global SHAP Drivers (RF, n = 2 000)", legend_bottom=False)
        fig_sh.update_layout(showlegend=False, margin=dict(l=215, r=68, t=60, b=48))
        fig_sh.update_xaxes(range=[0, float(top15_c["mean_abs_shap"].max()) * 1.24], title="Mean |SHAP value|")
        fig_sh.update_yaxes(title="", categoryorder="total ascending")
        st.plotly_chart(fig_sh, width="stretch", config=PLOTLY_CONFIG, alt="Horizontal bar chart of top 15 Track C pre-incident SHAP drivers")
        st.caption("Synthetic Track C SHAP attributions are associative (non-causal) and strictly separated from empirical Tracks A & B.")

        st.markdown("**Track C Anti-Leakage Manifest (`available_date <= event_start_date`; Exclusions `use_in_X = False`)**")
        st.dataframe(manifest_c[manifest_c["use_in_X"] == False][["column_name", "leakage_role", "description"]], width="stretch", hide_index=True, height=280)

    st.html('<div style="height: 2rem;"></div>')
