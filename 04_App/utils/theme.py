"""Shared visual styling, formatting helpers, and Plotly theme for CampusShield SA."""

from __future__ import annotations

import html
import streamlit as st

NAVY = "#0F2942"
NAVY_MID = "#173A5E"
SLATE_BG = "#F7F9FC"
CARD_BG = "#FFFFFF"
BORDER_SUBTLE = "#D9E2EC"
TEXT_PRIMARY = "#102A43"
MUTED_TEXT = "#486581"

LOW_GREEN = "#15803D"
LOW_GREEN_BG = "#ECFDF5"
ELEVATED_AMBER = "#D97706"
ELEVATED_AMBER_BG = "#FFFBEB"
CRITICAL_RED = "#B91C1C"
CRITICAL_RED_BG = "#FEF2F2"
ACCENT_BLUE = "#1D4ED8"
ACCENT_SKY = "#0284C7"

PLOTLY_CONFIG = {"displayModeBar": False}

ERROR_BAR_STYLE = dict(color="#F59E0B", thickness=2, width=4)

SHAP_FRIENDLY_LABELS: dict[str, str] = {
    # Track A (SCAD) top & simulator drivers
    "hist_etype_events_365d": "365d prior same-type count",
    "etype_9": "Anti-gov demonstration (etype 9)",
    "hist_etype_esc_rate_365d": "365d prior same-type esc. rate",
    "is_organised_action_etype": "Organised action event type",
    "is_strike_etype": "Strike event type",
    "npart": "Participant scale (npart)",
    "any_gov_target": "Gov / institutional target",
    "start_day_of_year": "Calendar day of year",
    "ops_total_domain_mentions": "SCAD-OPs domain mentions",
    "ops_total_org_count": "Organisational coalition count",
    "cgovtarget": "National gov / DHET / NSFAS target",
    "rgovtarget": "Regional / municipal gov target",
    "ops_dom09_any_cnt": "Education (Dom 09) org links",
    "ops_dom09_actor": "Education (Dom 09) actor",
    "ops_dom09_target": "Education (Dom 09) target",
    "hist_nat_events_90d": "90d national protest momentum",
    "hist_loc_esc_rate_all_prior": "Prior local escalation rate",
    "hist_loc_events_all_prior": "Prior local protest count",
    "hist_nat_esc_rate_90d": "90d national escalation rate",
    "npart_is_missing": "Participant count unreported",
    "is_demonstration_etype": "Demonstration event type",
    "sa_is_registration_window": "SA registration window (Jan–Feb)",
    "sa_is_nsfas_window": "SA NSFAS window (Feb/Mar/Aug)",
    # Track B (ACLED) top drivers
    "acled_hist_loc_riot_rate_365d": "365d local riot rate",
    "has_assoc_actor_1": "Associated actor / coalition",
    "acled_hist_loc_events_all_prior": "All-prior local event count",
    "longitude": "Longitude (spatial hotspot)",
    "latitude": "Latitude (spatial hotspot)",
    "acled_hist_prov_days_since_last_riot": "Days since provincial riot",
    "acled_hist_loc_events_365d": "365d local event count",
    "acled_hist_loc_days_since_last_event": "Days since last local event",
    "dow_cos": "Day-of-week cyclical (cos)",
    "dow_sin": "Day-of-week cyclical (sin)",
    "acled_hist_nat_riot_rate_30d": "30d national riot rate",
    "acled_hist_prov_events_90d": "90d provincial protest count",
    "acled_hist_nat_events_365d": "365d national event count",
    "acled_hist_prov_riot_rate_365d": "365d provincial riot rate",
    "dhet_prior_disclosed_prov_damage_zar": "Prior disclosed prov. DHET loss",
    "dhet_prior_disclosed_prov_damage_log1p": "Prior prov. DHET loss (log)",
}


def friendly_feature_name(col: str) -> str:
    """Return a plain-English operational label for an engineered feature slug."""
    if col in SHAP_FRIENDLY_LABELS:
        return SHAP_FRIENDLY_LABELS[col]
    return col.replace("_", " ")

CHART_PALETTE = [
    "#0F2942",
    "#1D4ED8",
    "#0284C7",
    "#D97706",
    "#B91C1C",
    "#15803D",
    "#64748B",
]


def fmt_int(value: int | float) -> str:
    """Format an integer with space-separated thousands (e.g. 22 109)."""
    return f"{int(round(float(value))):,}".replace(",", " ")


def fmt_zar(value: float, decimals: int = 2) -> str:
    """Format a South African Rand amount with space-separated thousands."""
    formatted = f"{float(value):,.{decimals}f}".replace(",", " ")
    return f"R{formatted}"


def fmt_zar_compact(value: float) -> str:
    """Format large Rand values compactly (e.g. R54.9M, R120.7M, R4.46B) for narrow metrics."""
    val = float(value)
    abs_val = abs(val)
    if abs_val >= 1_000_000_000:
        return f"R{val / 1_000_000_000:.2f}B"
    if abs_val >= 1_000_000:
        return f"R{val / 1_000_000:.1f}M"
    if abs_val >= 1_000:
        return f"R{val / 1_000:.1f}k"
    return f"R{val:,.0f}".replace(",", " ")


def fmt_pct(value: float, decimals: int = 1) -> str:
    """Format a percentage cleanly."""
    return f"{float(value):.{decimals}f}%"


def inject_executive_css() -> None:
    """Inject refined executive styling for cards, hero banners, pills, and spacing."""
    st.html(
        f"""
        <style>
        .cs-hero {{
            background: linear-gradient(135deg, {NAVY} 0%, {NAVY_MID} 62%, #1E4E79 100%);
            color: #FFFFFF;
            padding: 1.65rem 1.85rem;
            border-radius: 0.75rem;
            border: 1px solid #244A73;
            box-shadow: 0 4px 16px rgba(15, 41, 66, 0.12);
            margin-bottom: 1.15rem;
        }}
        .cs-hero-eyebrow {{
            font-size: 0.76rem;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #93C5FD;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }}
        .cs-hero-title {{
            font-size: 1.65rem;
            font-weight: 800;
            line-height: 1.2;
            margin: 0 0 0.5rem 0;
            color: #FFFFFF;
        }}
        .cs-hero-sub {{
            font-size: 0.96rem;
            line-height: 1.5;
            color: #E2E8F0;
            margin: 0;
        }}
        .cs-kpi-card {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-top: 4px solid {NAVY};
            border-radius: 0.65rem;
            padding: 1.05rem 1.15rem;
            box-shadow: 0 2px 6px rgba(16, 42, 67, 0.04);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 156px;
            height: 100%;
            box-sizing: border-box;
        }}
        .cs-kpi-card.accent-red {{ border-top-color: {CRITICAL_RED}; }}
        .cs-kpi-card.accent-amber {{ border-top-color: {ELEVATED_AMBER}; }}
        .cs-kpi-card.accent-green {{ border-top-color: {LOW_GREEN}; }}
        .cs-kpi-card.accent-blue {{ border-top-color: {ACCENT_BLUE}; }}
        .cs-kpi-label {{
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: {MUTED_TEXT};
            margin-bottom: 0.35rem;
        }}
        .cs-kpi-value {{
            font-size: clamp(1.08rem, 1.32vw, 1.42rem);
            font-weight: 800;
            color: {NAVY};
            line-height: 1.15;
            margin-bottom: 0.3rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .cs-kpi-delta {{
            font-size: 0.82rem;
            color: {MUTED_TEXT};
            line-height: 1.35;
            overflow-wrap: break-word;
            word-wrap: break-word;
        }}
        .cs-lead-banner {{
            padding: 0.55rem 0.85rem;
            border-radius: 0.5rem;
            font-size: 0.84rem;
            font-weight: 600;
            margin: 0.45rem 0 0.65rem 0;
            color: {TEXT_PRIMARY};
            border: 1px solid {BORDER_SUBTLE};
            border-left: 4px solid {NAVY};
            background: {CARD_BG};
        }}
        .cs-lead-banner.lead-low {{
            background: {LOW_GREEN_BG};
            border-left-color: {LOW_GREEN};
            color: {LOW_GREEN};
        }}
        .cs-lead-banner.lead-elevated {{
            background: {ELEVATED_AMBER_BG};
            border-left-color: {ELEVATED_AMBER};
            color: #92400E;
        }}
        .cs-lead-banner.lead-critical {{
            background: {CRITICAL_RED_BG};
            border-left-color: {CRITICAL_RED};
            color: {CRITICAL_RED};
        }}
        .cs-callout {{
            background: {CARD_BG};
            border: 1px solid {BORDER_SUBTLE};
            border-left: 5px solid {NAVY};
            border-radius: 0.55rem;
            padding: 0.95rem 1.15rem;
            margin: 0.65rem 0 1.0rem 0;
            color: {TEXT_PRIMARY};
        }}
        .cs-callout.warn {{
            background: {ELEVATED_AMBER_BG};
            border-left-color: {ELEVATED_AMBER};
        }}
        .cs-callout.critical {{
            background: {CRITICAL_RED_BG};
            border-left-color: {CRITICAL_RED};
        }}
        .cs-callout.good {{
            background: {LOW_GREEN_BG};
            border-left-color: {LOW_GREEN};
        }}
        .cs-callout-title {{
            font-weight: 700;
            font-size: 0.92rem;
            margin-bottom: 0.25rem;
            color: {NAVY};
        }}
        .cs-callout-body {{
            font-size: 0.88rem;
            line-height: 1.48;
            color: {TEXT_PRIMARY};
        }}
        .cs-pill {{
            display: inline-block;
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }}
        .cs-pill-low {{
            background: {LOW_GREEN_BG};
            color: {LOW_GREEN};
            border: 1px solid #86EFAC;
        }}
        .cs-pill-elevated {{
            background: {ELEVATED_AMBER_BG};
            color: {ELEVATED_AMBER};
            border: 1px solid #FCD34D;
        }}
        .cs-pill-critical {{
            background: {CRITICAL_RED_BG};
            color: {CRITICAL_RED};
            border: 1px solid #FCA5A5;
        }}
        .cs-sidebar-brand {{
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(147, 197, 253, 0.25);
            border-radius: 0.6rem;
            padding: 0.9rem 0.95rem;
            margin-bottom: 0.75rem;
        }}
        .cs-sidebar-title {{
            color: #FFFFFF;
            font-size: 1.05rem;
            font-weight: 800;
            margin: 0 0 0.2rem 0;
        }}
        .cs-sidebar-sub {{
            color: #93C5FD;
            font-size: 0.76rem;
            font-weight: 600;
            margin: 0;
        }}
        .cs-guardrail-box {{
            background: rgba(21, 128, 61, 0.18);
            border: 1px solid rgba(134, 239, 172, 0.45);
            border-radius: 0.55rem;
            padding: 0.78rem 0.85rem;
            margin-top: 0.75rem;
            color: #ECFDF5;
            font-size: 0.78rem;
            line-height: 1.42;
        }}
        .cs-guardrail-title {{
            font-weight: 800;
            color: #86EFAC;
            margin-bottom: 0.25rem;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        </style>
        """
    )


def render_sidebar_brand() -> None:
    """Render persistent executive branding and Section 17 Constitutional Guardrail in sidebar."""
    with st.sidebar:
        st.html(
            """
            <div class="cs-sidebar-brand">
              <div class="cs-sidebar-title">CampusShield SA</div>
              <div class="cs-sidebar-sub">UWC | DIRISA SDC 2026 Track 02</div>
            </div>
            """
        )
        st.html(
            """
            <div class="cs-guardrail-box">
              <div class="cs-guardrail-title">Section 17 Constitutional Guardrail</div>
              Alerts trigger <strong>non-securitised mediation</strong> and institutional friction
              relief (residence, NSFAS, registration support) — <strong>never</strong> student
              surveillance, profiling, or protest bans.
            </div>
            """
        )


def render_hero(eyebrow: str, title: str, subtitle: str) -> None:
    """Render an executive dark-navy hero banner."""
    st.html(
        f"""
        <div class="cs-hero">
          <div class="cs-hero-eyebrow">{html.escape(eyebrow)}</div>
          <div class="cs-hero-title">{html.escape(title)}</div>
          <div class="cs-hero-sub">{html.escape(subtitle)}</div>
        </div>
        """
    )


def render_kpi_card(label: str, value: str, subtitle: str, accent: str = "navy") -> None:
    """Render a styled KPI metric card."""
    accent_cls = "" if accent == "navy" else f"accent-{accent}"
    st.html(
        f"""
        <div class="cs-kpi-card {accent_cls}">
          <div class="cs-kpi-label">{html.escape(label)}</div>
          <div class="cs-kpi-value">{html.escape(value)}</div>
          <div class="cs-kpi-delta">{html.escape(subtitle)}</div>
        </div>
        """
    )


def render_callout(title: str, body: str, variant: str = "info") -> None:
    """Render a clean executive takeaway callout banner."""
    cls = "" if variant == "info" else variant
    st.html(
        f"""
        <div class="cs-callout {cls}">
          <div class="cs-callout-title">{html.escape(title)}</div>
          <div class="cs-callout-body">{html.escape(body)}</div>
        </div>
        """
    )


def risk_badge_html(tier: str) -> str:
    """Return an HTML status pill for Low, Elevated, or Critical risk tiers."""
    t = tier.lower()
    if "critical" in t:
        cls = "cs-pill-critical"
    elif "elevated" in t:
        cls = "cs-pill-elevated"
    else:
        cls = "cs-pill-low"
    return f'<span class="cs-pill {cls}">{html.escape(tier)}</span>'


def apply_plotly_theme(fig, height: int = 420, title: str | None = None, legend_bottom: bool = True):
    """Apply consistent executive Plotly styling and avoid label clipping."""
    layout_kwargs = dict(
        template="plotly_white",
        height=height,
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", size=12, color=TEXT_PRIMARY),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=CARD_BG,
        margin=dict(l=52, r=64, t=64 if title else 28, b=78 if legend_bottom else 48),
        hoverlabel=dict(bgcolor=NAVY, font_size=12, font_color="#FFFFFF"),
        legend_title_text="",
    )
    if legend_bottom:
        layout_kwargs["legend"] = dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            title_text="",
            bgcolor="rgba(255,255,255,0)",
        )
    else:
        layout_kwargs["legend"] = dict(
            title_text="",
            bgcolor="rgba(255,255,255,0.85)",
        )
    if title:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=14, color=NAVY, family="Inter, Segoe UI, Arial, sans-serif"),
            x=0.01,
            xanchor="left",
            y=0.96,
            yanchor="top",
        )
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(showgrid=False, linecolor=BORDER_SUBTLE, tickfont=dict(color=MUTED_TEXT))
    fig.update_yaxes(gridcolor="#EBF0F5", linecolor=BORDER_SUBTLE, tickfont=dict(color=MUTED_TEXT))
    return fig
