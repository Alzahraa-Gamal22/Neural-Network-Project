"""Standalone Streamlit application for Banking Customer Intent Detection."""

from __future__ import annotations

import html

import altair as alt
import pandas as pd
import streamlit as st

from predictor import (
    BankingIntentPredictor,
    InvalidInputError,
    ModelUnavailableError,
    PredictionResult,
)

st.set_page_config(
    page_title="Banking Customer Intent Detection",
    page_icon="🏦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

EXAMPLE_INQUIRIES: list[tuple[str, str]] = [
    ("ATM swallowed card", "My card was swallowed by the ATM"),
    ("Charged twice", "Why was I charged twice for this transaction?"),
    ("Forgot passcode", "I forgot my app passcode and can't log in"),
    ("Card hasn't arrived", "My new card still hasn't arrived after two weeks"),
]


def inject_styles() -> None:
    """Apply dark-navy banking AI theme with cyan/blue accents and clean card layout."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap');

:root {
    --bg-primary: #060d1b;
    --bg-card: rgba(13, 24, 45, 0.88);
    --bg-card-elevated: rgba(17, 31, 58, 0.94);
    --border-subtle: rgba(56, 189, 248, 0.18);
    --border-glow: rgba(34, 211, 238, 0.42);
    --cyan: #22d3ee;
    --blue: #3b82f6;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
}

/* Base layout & dark navy backdrop */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 15% 10%, rgba(34, 211, 238, 0.09) 0%, transparent 42%),
        radial-gradient(circle at 85% 15%, rgba(59, 130, 246, 0.11) 0%, transparent 45%),
        linear-gradient(180deg, #060d1b 0%, #081124 100%);
    color: var(--text-primary);
}

/* Hide default Streamlit chrome for a focused standalone tool */
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
    height: 0;
}

.block-container {
    max-width: 860px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

/* Hero header */
.hero-wrap {
    margin-bottom: 1.5rem;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.3rem 0.78rem;
    border-radius: 999px;
    background: rgba(34, 211, 238, 0.1);
    border: 1px solid rgba(34, 211, 238, 0.28);
    color: #67e8f9;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.85rem;
}

.hero-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #22d3ee;
    box-shadow: 0 0 8px #22d3ee;
}

.hero-title {
    font-size: clamp(1.85rem, 3.6vw, 2.4rem);
    font-weight: 700;
    letter-spacing: -0.025em;
    line-height: 1.18;
    margin: 0 0 0.55rem 0;
    background: linear-gradient(135deg, #f8fafc 0%, #bae6fd 55%, #22d3ee 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-subtitle {
    color: var(--text-secondary);
    font-size: 0.98rem;
    line-height: 1.55;
    margin: 0;
    max-width: 680px;
}

/* Input panel */
.section-label {
    color: #cbd5e1;
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin: 0.35rem 0 0.55rem 0;
}

div[data-testid="stTextArea"] textarea {
    background-color: rgba(11, 21, 40, 0.95) !important;
    color: #f8fafc !important;
    border: 1px solid rgba(56, 189, 248, 0.24) !important;
    border-radius: 14px !important;
    padding: 0.95rem 1.05rem !important;
    font-size: 0.98rem !important;
    line-height: 1.55 !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stTextArea"] textarea:focus {
    border-color: #22d3ee !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.14) !important;
}

div[data-testid="stTextArea"] textarea::placeholder {
    color: #64748b !important;
}

/* Buttons */
div[data-testid="stButton"] > button {
    border-radius: 11px !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
    padding: 0.62rem 1.15rem !important;
    transition: all 0.18s ease !important;
}

div[data-testid="stButton"] > button[kind="primary"] {
    background: linear-gradient(135deg, #06b6d4 0%, #2563eb 100%) !important;
    border: 1px solid rgba(103, 232, 249, 0.35) !important;
    color: #ffffff !important;
    box-shadow: 0 6px 20px rgba(6, 182, 212, 0.25) !important;
}

div[data-testid="stButton"] > button[kind="primary"]:hover {
    filter: brightness(1.08);
    box-shadow: 0 8px 24px rgba(34, 211, 238, 0.35) !important;
    transform: translateY(-1px);
}

div[data-testid="stButton"] > button[kind="secondary"] {
    background: rgba(15, 29, 54, 0.85) !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    color: #cbd5e1 !important;
}

div[data-testid="stButton"] > button[kind="secondary"]:hover {
    border-color: rgba(34, 211, 238, 0.45) !important;
    color: #f8fafc !important;
    background: rgba(20, 38, 70, 0.95) !important;
}

/* Cards */
.glass-card,
.st-key-top3_card {
    background: var(--bg-card) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 16px !important;
    padding: 1.35rem 1.45rem !important;
    margin-top: 1rem;
    box-shadow: 0 12px 32px rgba(2, 6, 23, 0.45);
}

.main-pred-card {
    background: linear-gradient(145deg, rgba(14, 28, 54, 0.96) 0%, rgba(10, 20, 40, 0.96) 100%);
    border: 1px solid var(--border-glow);
    border-radius: 16px;
    padding: 1.45rem 1.55rem;
    margin-top: 1.25rem;
    box-shadow: 0 14px 36px rgba(6, 182, 212, 0.12);
}

.card-kicker {
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 0.45rem;
}

.pred-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 1rem;
}

.pred-title {
    font-size: clamp(1.3rem, 2.5vw, 1.65rem);
    font-weight: 700;
    color: #f8fafc;
    margin: 0 0 0.4rem 0;
    line-height: 1.22;
}

.intent-code {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: #67e8f9;
    background: rgba(6, 182, 212, 0.12);
    border: 1px solid rgba(34, 211, 238, 0.25);
    padding: 0.22rem 0.6rem;
    border-radius: 7px;
}

.conf-readout {
    text-align: right;
}

.conf-value {
    font-size: 2rem;
    font-weight: 700;
    line-height: 1;
    color: #22d3ee;
    letter-spacing: -0.02em;
}

.conf-tier {
    display: inline-block;
    margin-top: 0.4rem;
    padding: 0.18rem 0.58rem;
    border-radius: 999px;
    font-size: 0.73rem;
    font-weight: 600;
}

.tier-high {
    background: rgba(16, 185, 129, 0.14);
    color: #6ee7b7;
    border: 1px solid rgba(16, 185, 129, 0.32);
}

.tier-medium {
    background: rgba(56, 189, 248, 0.14);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.32);
}

.tier-low {
    background: rgba(245, 158, 11, 0.14);
    color: #fcd34d;
    border: 1px solid rgba(245, 158, 11, 0.32);
}

/* Confidence bar */
.conf-track {
    width: 100%;
    height: 11px;
    background: rgba(15, 23, 42, 0.95);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 999px;
    overflow: hidden;
}

.conf-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #06b6d4 0%, #3b82f6 65%, #60a5fa 100%);
    box-shadow: 0 0 12px rgba(34, 211, 238, 0.45);
}

.conf-scale {
    display: flex;
    justify-content: space-between;
    font-size: 0.74rem;
    color: var(--text-muted);
    margin-top: 0.4rem;
}

/* Top-3 list rows */
.rank-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.65rem 0.85rem;
    border-radius: 11px;
    background: rgba(15, 28, 52, 0.72);
    border: 1px solid rgba(56, 189, 248, 0.12);
    margin-bottom: 0.55rem;
}

.rank-row:last-child {
    margin-bottom: 0;
}

.rank-left {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    min-width: 0;
}

.rank-badge {
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.78rem;
    font-weight: 700;
    flex-shrink: 0;
}

.rank-1 {
    background: rgba(34, 211, 238, 0.18);
    color: #22d3ee;
    border: 1px solid rgba(34, 211, 238, 0.38);
}

.rank-2 {
    background: rgba(59, 130, 246, 0.18);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.35);
}

.rank-3 {
    background: rgba(99, 102, 241, 0.16);
    color: #a5b4fc;
    border: 1px solid rgba(99, 102, 241, 0.3);
}

.rank-name {
    font-size: 0.92rem;
    font-weight: 600;
    color: #f1f5f9;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.rank-raw {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    color: #64748b;
}

.rank-pct {
    font-size: 0.92rem;
    font-weight: 700;
    color: #e2e8f0;
    flex-shrink: 0;
}

.interp-text {
    color: #cbd5e1;
    font-size: 0.97rem;
    line-height: 1.6;
    margin: 0;
}

.unavailable-card {
    background: rgba(30, 27, 46, 0.9);
    border: 1px solid rgba(248, 113, 113, 0.4);
    border-radius: 16px;
    padding: 1.4rem 1.5rem;
    margin-top: 1.25rem;
}

.unavailable-title {
    color: #fca5a5;
    font-size: 1.08rem;
    font-weight: 700;
    margin: 0 0 0.45rem 0;
}

.unavailable-body {
    color: #e2e8f0;
    font-size: 0.94rem;
    line-height: 1.55;
    margin: 0;
}

@media (max-width: 640px) {
    .conf-readout {
        text-align: left;
    }
}
</style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def get_predictor() -> BankingIntentPredictor:
    """Load and cache the trained model and preprocessing artifacts once."""
    return BankingIntentPredictor()


def _init_session_state() -> None:
    if "inquiry_input" not in st.session_state:
        st.session_state["inquiry_input"] = ""
    if "prediction_result" not in st.session_state:
        st.session_state["prediction_result"] = None
    if "input_warning" not in st.session_state:
        st.session_state["input_warning"] = None
    if "run_pending" not in st.session_state:
        st.session_state["run_pending"] = False


def _on_select_example(example_text: str) -> None:
    st.session_state["inquiry_input"] = example_text
    st.session_state["input_warning"] = None
    st.session_state["run_pending"] = True


def _on_clear() -> None:
    st.session_state["inquiry_input"] = ""
    st.session_state["prediction_result"] = None
    st.session_state["input_warning"] = None
    st.session_state["run_pending"] = False


def _confidence_tier(confidence_pct: float) -> tuple[str, str]:
    if confidence_pct >= 75.0:
        return "High Confidence", "tier-high"
    if confidence_pct >= 45.0:
        return "Moderate Confidence", "tier-medium"
    return "Low Confidence", "tier-low"


def render_main_prediction(result: PredictionResult) -> None:
    """Render the primary predicted banking intent and confidence indicator."""
    top = result.top_prediction
    tier_label, tier_class = _confidence_tier(top.confidence_pct)
    clamped_width = max(1.5, min(100.0, top.confidence_pct))

    st.markdown(
        f"""
<div class="main-pred-card">
<div class="card-kicker">Main Prediction</div>
<div class="pred-header">
<div>
<div class="pred-title">{html.escape(top.display_name)}</div>
<span class="intent-code">{html.escape(top.raw_intent)}</span>
</div>
<div class="conf-readout">
<div class="conf-value">{top.confidence_pct:.2f}%</div>
<span class="conf-tier {tier_class}">{tier_label}</span>
</div>
</div>
<div class="conf-track" role="progressbar" aria-valuenow="{top.confidence_pct:.1f}" aria-valuemin="0" aria-valuemax="100">
<div class="conf-fill" style="width: {clamped_width:.2f}%;"></div>
</div>
<div class="conf-scale">
<span>0%</span>
<span>Model Confidence</span>
<span>100%</span>
</div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_top_3_predictions(result: PredictionResult) -> None:
    """Render the top 3 intent candidates with a horizontal comparison bar chart."""
    with st.container(border=True, key="top3_card"):
        rows_html = ['<div class="card-kicker">Top 3 Predictions</div>']
        for item in result.top_3:
            rows_html.append(
                f'<div class="rank-row">'
                f'<div class="rank-left">'
                f'<span class="rank-badge rank-{item.rank}">#{item.rank}</span>'
                f'<div style="min-width:0;">'
                f'<div class="rank-name">{html.escape(item.display_name)}</div>'
                f'<div class="rank-raw">{html.escape(item.raw_intent)}</div>'
                f'</div>'
                f'</div>'
                f'<div class="rank-pct">{item.confidence_pct:.2f}%</div>'
                f'</div>'
            )
        st.markdown("".join(rows_html), unsafe_allow_html=True)

        chart_df = pd.DataFrame(
            [
                {
                    "Intent": item.display_name,
                    "RawIntent": item.raw_intent,
                    "Confidence": round(item.confidence_pct, 2),
                    "Label": f"{item.confidence_pct:.2f}%",
                    "Rank": f"#{item.rank}",
                }
                for item in result.top_3
            ]
        )

        max_conf = float(chart_df["Confidence"].max())
        if max_conf > 80.0:
            x_upper = 116.0
            x_ticks = [0, 25, 50, 75, 100]
        else:
            x_upper = max(25.0, min(116.0, max_conf * 1.25))
            x_ticks = None

        color_scale = alt.Scale(
            domain=["#1", "#2", "#3"],
            range=["#22d3ee", "#3b82f6", "#1d4ed8"],
        )

        axis_kwargs = {
            "labelColor": "#94a3b8",
            "titleColor": "#94a3b8",
            "gridColor": "rgba(148, 163, 184, 0.12)",
            "domainColor": "rgba(148, 163, 184, 0.2)",
            "tickCount": 5,
        }
        if x_ticks is not None:
            axis_kwargs["values"] = x_ticks

        bars = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusTopRight=7, cornerRadiusBottomRight=7, size=26)
            .encode(
                x=alt.X(
                    "Confidence:Q",
                    scale=alt.Scale(domain=[0, x_upper]),
                    title="Confidence (%)",
                    axis=alt.Axis(**axis_kwargs),
                ),
                y=alt.Y(
                    "Intent:N",
                    sort="-x",
                    title=None,
                    axis=alt.Axis(
                        labelColor="#e2e8f0",
                        labelFontSize=12,
                        labelLimit=240,
                        ticks=False,
                        domain=False,
                    ),
                ),
                color=alt.Color("Rank:N", scale=color_scale, legend=None),
                tooltip=[
                    alt.Tooltip("Intent:N", title="Intent"),
                    alt.Tooltip("RawIntent:N", title="Category Key"),
                    alt.Tooltip("Confidence:Q", title="Confidence (%)", format=".2f"),
                ],
            )
        )

        labels = (
            alt.Chart(chart_df)
            .mark_text(align="left", baseline="middle", dx=8, color="#e2e8f0", fontSize=12, fontWeight=600)
            .encode(
                x=alt.X("Confidence:Q"),
                y=alt.Y("Intent:N", sort="-x"),
                text=alt.Text("Label:N"),
            )
        )

        chart = (
            (bars + labels)
            .properties(height=150, background="transparent")
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(chart, width="stretch", theme=None)


def render_interpretation(result: PredictionResult) -> None:
    """Render a concise, human-understandable explanation of the predicted intent."""
    top = result.top_prediction
    st.markdown(
        f"""
<div class="glass-card">
<div class="card-kicker">Result Interpretation</div>
<p class="interp-text">{html.escape(top.description)}</p>
</div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Render the standalone Banking Customer Intent Detection application."""
    inject_styles()
    _init_session_state()

    st.markdown(
        """
<div class="hero-wrap">
<div class="hero-badge"><span class="hero-dot"></span>77 Banking Intent Categories</div>
<h1 class="hero-title">Banking Customer Intent Detection</h1>
<p class="hero-subtitle">
Enter a customer banking inquiry or problem in natural language to identify the most likely intent category and model confidence.
</p>
</div>
        """,
        unsafe_allow_html=True,
    )

    try:
        predictor = get_predictor()
    except ModelUnavailableError as exc:
        st.markdown(
            f"""
<div class="unavailable-card">
<div class="unavailable-title">Trained Model Unavailable</div>
<p class="unavailable-body">{html.escape(str(exc))}</p>
</div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown('<div class="section-label">Customer Inquiry</div>', unsafe_allow_html=True)
    st.text_area(
        label="Customer Inquiry",
        key="inquiry_input",
        height=125,
        placeholder="e.g., My card was swallowed by the ATM when I tried to withdraw cash...",
        label_visibility="collapsed",
    )

    btn_col1, btn_col2, _ = st.columns([1.2, 1.0, 2.8])
    with btn_col1:
        analyze_clicked = st.button("Analyze", type="primary", width="stretch")
    with btn_col2:
        st.button("Clear", type="secondary", width="stretch", on_click=_on_clear)

    st.markdown('<div class="section-label" style="margin-top: 1.05rem;">Try an Example</div>', unsafe_allow_html=True)
    ex_cols = st.columns(len(EXAMPLE_INQUIRIES))
    for col, (short_label, full_text) in zip(ex_cols, EXAMPLE_INQUIRIES):
        with col:
            st.button(
                short_label,
                key=f"example_{short_label}",
                type="secondary",
                width="stretch",
                on_click=_on_select_example,
                args=(full_text,),
            )

    should_run = analyze_clicked or st.session_state.pop("run_pending", False)
    if should_run:
        query = st.session_state.get("inquiry_input", "")
        try:
            with st.spinner("Analyzing inquiry..."):
                st.session_state["prediction_result"] = predictor.predict(query)
                st.session_state["input_warning"] = None
        except InvalidInputError as exc:
            st.session_state["prediction_result"] = None
            st.session_state["input_warning"] = str(exc)
        except Exception as exc:
            st.session_state["prediction_result"] = None
            st.session_state["input_warning"] = f"Unable to complete prediction: {exc}"

    if st.session_state.get("input_warning"):
        st.warning(st.session_state["input_warning"])

    result: PredictionResult | None = st.session_state.get("prediction_result")
    if result is not None:
        render_main_prediction(result)
        render_top_3_predictions(result)
        render_interpretation(result)


if __name__ == "__main__":
    main()
