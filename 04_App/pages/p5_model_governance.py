"""Page 5 — Model Benchmarks, Global SHAP & Data Governance."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.loader import (
    load_acled_he_hgb_summary,
    load_acled_he_yearly_oof,
    load_feature_manifest,
    load_model_metrics,
    load_shap_acled,
    load_shap_scad,
)
from utils.theme import (
    ACCENT_BLUE,
    CRITICAL_RED,
    ELEVATED_AMBER,
    LOW_GREEN,
    NAVY,
    PLOTLY_CONFIG,
    apply_plotly_theme,
    fmt_int,
    render_callout,
    render_hero,
)


def render() -> None:
    """Render Page 5: Model Benchmarks, Global SHAP & Data Governance."""
    metrics = load_model_metrics()
    shap_scad = load_shap_scad()
    shap_acled = load_shap_acled()
    manifest = load_feature_manifest()

    render_hero(
        eyebrow="Compulsory Objective 2 • Rigorous Evaluation, Explainability & Governance",
        title="Model Benchmarks, Global SHAP & Anti-Leakage Audit",
        subtitle=(
            "5-fold Stratified Cross-Validation results across Track A (SCAD Escalation) and "
            "Track B (ACLED Violent Riot), global SHAP attribution tables, and full manifest provenance."
        ),
    )

    tab_cv, tab_shap, tab_gov = st.tabs([
        "CV & Subgroup Performance",
        "Global SHAP Importance",
        "Anti-Leakage Feature Manifest",
    ])

    with tab_cv:
        c1, c2 = st.columns([1.2, 1.0])
        with c1:
            track_choice = st.segmented_control(
                "Select modelling track",
                options=["Track_A_SCAD", "Track_B_ACLED"],
                format_func=lambda t: "Track A: SCAD (1 133)" if t == "Track_A_SCAD" else "Track B: ACLED (22 109)",
                default="Track_A_SCAD",
                key="p5_track",
            )
            if track_choice is None:
                track_choice = "Track_A_SCAD"
        with c2:
            thresh_choice = st.segmented_control(
                "Evaluation threshold",
                options=[0.30, 0.50],
                format_func=lambda v: "0.30 (Early-Warning)" if v == 0.30 else "0.50 (Default)",
                default=0.30,
                key="p5_thresh",
            )
            if thresh_choice is None:
                thresh_choice = 0.30

        track_label = "Track A: SCAD (1 133)" if track_choice == "Track_A_SCAD" else "Track B: ACLED (22 109)"

        ov_sub = metrics[
            (metrics["track"] == track_choice)
            & (metrics["eval_scope"] == "overall_5fold_cv")
            & (metrics["threshold"].round(2) == round(thresh_choice, 2))
        ].copy()

        metric_cols = [
            ("recall_mean", "recall_std", "Recall"),
            ("pr_auc_mean", "pr_auc_std", "PR-AUC"),
            ("roc_auc_mean", "roc_auc_std", "ROC-AUC"),
            ("f1_mean", "f1_std", "F1-score"),
            ("precision_mean", "precision_std", "Precision"),
        ]
        fig_comp = go.Figure()
        model_colours = {"LogisticRegression": "#64748B", "RandomForest": NAVY, "LightGBM": ACCENT_BLUE}
        for _, row in ov_sub.iterrows():
            m_name = row["model"]
            fig_comp.add_trace(
                go.Bar(
                    name=m_name,
                    x=[lbl for _, _, lbl in metric_cols],
                    y=[float(row[mc]) for mc, _, _ in metric_cols],
                    error_y=dict(type="data", array=[float(row[sc]) for _, sc, _ in metric_cols], visible=True, thickness=1.5),
                    marker_color=model_colours.get(m_name, NAVY),
                    hovertemplate="<b>" + m_name + "</b><br>%{x}: %{y:.4f}<extra></extra>",
                )
            )
        fig_comp.update_layout(barmode="group")
        apply_plotly_theme(
            fig_comp,
            height=420,
            title=f"5-Fold Stratified CV Comparison — {track_label} (Threshold = {thresh_choice:.2f})",
        )
        fig_comp.update_layout(
            legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
        )
        fig_comp.update_yaxes(range=[0, 1.08], title="Score (Mean ± 1 Std)")
        st.plotly_chart(
            fig_comp,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Grouped bar chart comparing Logistic Regression, Random Forest, and LightGBM across 5-fold CV metrics",
        )

        st.markdown("#### Overall 5-Fold CV Metrics (Both Thresholds)")
        ov_all = metrics[(metrics["track"] == track_choice) & (metrics["eval_scope"] == "overall_5fold_cv")][
            ["model", "threshold", "recall_mean", "recall_std", "pr_auc_mean", "roc_auc_mean", "f1_mean", "precision_mean"]
        ]
        st.dataframe(ov_all, width="stretch", hide_index=True)

        st.markdown("#### Out-of-Fold Subgroup Slices (Screening Aids Outside X)")
        sg_all = metrics[(metrics["track"] == track_choice) & (metrics["eval_scope"] == "oof_subgroup_slice")][
            ["subgroup", "model", "threshold", "n_samples", "n_positives", "recall_mean", "pr_auc_mean", "roc_auc_mean", "f1_mean", "precision_mean"]
        ]
        st.dataframe(sg_all, width="stretch", hide_index=True)

        if track_choice == "Track_B_ACLED":
            hgb_sum = load_acled_he_hgb_summary()
            he_yearly = load_acled_he_yearly_oof()

            st.markdown("#### Higher-Education Screened Subset Validation — HistGradientBoosting (n = 2 022)")
            st.caption(
                "Out-of-fold 5-fold Stratified CV validation trained strictly on the 73 manifest-verified pre-outcome "
                "predictors (use_in_X = True), with acled_higher_ed_screen_flag used strictly outside X to isolate "
                "the 2 022 higher-education screened cohort and yearly risk trend."
            )
            st.dataframe(
                hgb_sum[
                    ["cohort_label", "threshold", "n_samples", "n_positives", "recall_mean", "pr_auc_mean", "roc_auc_mean", "f1_mean", "precision_mean"]
                ],
                width="stretch",
                hide_index=True,
            )

            flag_col = "flagged_at_030_rate" if round(thresh_choice, 2) == 0.30 else "flagged_at_050_rate"
            flag_lbl = f"Flagged Share at Threshold {thresh_choice:.2f} (%)"
            fig_he = go.Figure()
            fig_he.add_trace(
                go.Scatter(
                    x=he_yearly["event_year"],
                    y=he_yearly["observed_riot_rate"] * 100.0,
                    mode="lines+markers",
                    name="Observed Violent-Riot Rate (%)",
                    line=dict(color=CRITICAL_RED, width=2.4),
                    marker=dict(size=6),
                )
            )
            fig_he.add_trace(
                go.Scatter(
                    x=he_yearly["event_year"],
                    y=he_yearly["mean_pred_prob"] * 100.0,
                    mode="lines+markers",
                    name="Mean OOF Predicted Probability (%)",
                    line=dict(color=NAVY, width=2.2),
                    marker=dict(size=5),
                )
            )
            fig_he.add_trace(
                go.Scatter(
                    x=he_yearly["event_year"],
                    y=he_yearly[flag_col] * 100.0,
                    mode="lines+markers",
                    name=flag_lbl,
                    line=dict(color=ELEVATED_AMBER, width=2.0, dash="dash"),
                    marker=dict(size=5),
                )
            )
            apply_plotly_theme(
                fig_he,
                height=390,
                title="Yearly Out-of-Fold Risk Trajectory — Higher-Education Screened ACLED Events (n = 2 022)",
            )
            fig_he.update_layout(
                legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, title_text="")
            )
            fig_he.update_xaxes(title="Year")
            fig_he.update_yaxes(title="Rate / Probability (%)", range=[0, 105])
            st.plotly_chart(
                fig_he,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt="Line chart comparing yearly observed riot rate and HistGradientBoosting out-of-fold risk predictions across 2 022 higher-education screened events",
            )

    with tab_shap:
        st.markdown("### Global SHAP Feature Importance (Top 15 Drivers)")

        top15_sc = shap_scad.head(15).copy()
        fig_s1 = px.bar(
            top15_sc,
            x="mean_abs_shap",
            y="feature",
            orientation="h",
            color="feature_group",
            color_discrete_sequence=[NAVY, ACCENT_BLUE, ELEVATED_AMBER, LOW_GREEN, "#64748B", CRITICAL_RED],
            text=[f"{v:.4f}" for v in top15_sc["mean_abs_shap"]],
        )
        fig_s1.update_traces(textposition="outside", cliponaxis=False)
        apply_plotly_theme(fig_s1, height=480, title="SCAD Global SHAP — RandomForest (n = 1 133)")
        fig_s1.update_layout(margin=dict(l=245, r=68, t=60, b=82), legend_title_text="")
        fig_s1.update_xaxes(range=[0, float(top15_sc["mean_abs_shap"].max()) * 1.24], title="Mean |SHAP value|")
        fig_s1.update_yaxes(title="", categoryorder="total ascending")
        st.plotly_chart(
            fig_s1,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Horizontal bar chart of top 15 global SHAP features for SCAD RandomForest",
        )

        top15_ac = shap_acled.head(15).copy()
        fig_s2 = px.bar(
            top15_ac,
            x="mean_abs_shap",
            y="feature",
            orientation="h",
            color="feature_group",
            color_discrete_sequence=[NAVY, ACCENT_BLUE, ELEVATED_AMBER, LOW_GREEN, "#64748B"],
            text=[f"{v:.4f}" for v in top15_ac["mean_abs_shap"]],
        )
        fig_s2.update_traces(textposition="outside", cliponaxis=False)
        apply_plotly_theme(fig_s2, height=480, title="ACLED Global SHAP — LightGBM (n = 2 000 stratified sample)")
        fig_s2.update_layout(margin=dict(l=245, r=68, t=60, b=82), legend_title_text="")
        fig_s2.update_xaxes(range=[0, float(top15_ac["mean_abs_shap"].max()) * 1.24], title="Mean |SHAP value|")
        fig_s2.update_yaxes(title="", categoryorder="total ascending")
        st.plotly_chart(
            fig_s2,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt="Horizontal bar chart of top 15 global SHAP features for ACLED LightGBM",
        )

    with tab_gov:
        st.markdown("### Feature Manifest & Anti-Leakage Governance Audit")
        man_summary = (
            manifest.groupby(["output_table", "leakage_role", "use_in_X"], as_index=False)
            .size()
            .rename(columns={"size": "column_count"})
        )
        st.markdown("**Feature Manifest Breakdown (`feature_manifest.csv`)**")
        st.dataframe(man_summary, width="stretch", hide_index=True)

        excluded_cols = manifest[manifest["use_in_X"] == False][["output_table", "column_name", "leakage_role", "description"]]
        st.markdown("**Strictly Excluded Non-Predictor & Leakage Columns (`use_in_X = False`)**")
        st.dataframe(excluded_cols, width="stretch", hide_index=True, height=320)

        render_callout(
            title="Methodological Limitations & Section 17 Ethical Guardrails",
            body=(
                "1. SCAD covers 1990–2017 and SCAD-OPs covers 1990–2016 (all 34 events in 2017 have has_ops_match = 0). "
                "2. Participant size (npart) is missing in 589 of 1 133 SCAD events (51.99%) and is handled via in-fold "
                "median imputation + explicit npart_is_missing indicators. "
                "3. locnum and gislocnum are encoded strictly as categorical locality types, never counts. "
                "4. All outputs comply with Section 17 of the Constitution — supporting mediation and safety readiness only."
            ),
            variant="good",
        )

    st.html('<div style="height: 2rem;"></div>')
