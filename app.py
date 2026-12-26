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
    page_title="Banking customer intent detection",
    layout="wide",
    initial_sidebar_state="collapsed",
)

EXAMPLE_INQUIRIES: list[tuple[str, str]] = [
    ("ATM swallowed card", "My card was swallowed by the ATM"),
    ("Charged twice", "Why was I charged twice for this transaction?"),
    ("Forgot passcode", "I forgot my app passcode and can't log in"),
    ("Card hasn't arrived", "My new card still hasn't arrived after two weeks"),
]


def inject_styles() -> None:
    """Apply a light, high-contrast internal banking tool theme using IBM Plex Sans."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');

:root {
    --navy: #0f233c;
    --navy-muted: #dbe4f0;
    --bg: #f4f6f9;
    --card: #ffffff;
    --ink: #0f233c;
    --muted: #4b5b70;
    --line: #d4dde7;
    --input-line: #76869c;
    --brand: #0b4f8a;
    --brand-hover: #083d6b;
    --brand-tint: #eef4fa;
    --radius-card: 10px;
    --radius-control: 8px;
}

html, body, .stApp, .stApp p, .stApp span, .stApp div, .stApp label,
.stApp button, .stApp textarea, .stApp h1, .stApp h2, .stApp h3 {
    font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background-color: var(--bg);
    color: var(--ink);
}

#MainMenu, footer, header[data-testid="stHeader"], div[data-testid="stToolbar"] {
    display: none;
}

.block-container {
    max-width: 1180px;
    padding: 1.25rem 1.5rem 2.75rem;
}

/* Header */
.app-header {
    background-color: var(--navy);
    border-bottom: 4px solid var(--brand);
    border-radius: var(--radius-card);
    padding: 1.5rem 1.75rem;
    margin-bottom: 1.25rem;
}

.app-header-kicker {
    color: #b7c9df;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 0 0 0.35rem;
}

.app-header h1 {
    color: #ffffff;
    font-size: clamp(1.375rem, 2.2vw, 1.75rem);
    font-weight: 600;
    line-height: 1.25;
    margin: 0 0 0.4rem;
    padding: 0;
}

.app-header p {
    color: var(--navy-muted);
    font-size: 0.95rem;
    line-height: 1.55;
    margin: 0;
    max-width: 72ch;
}

/* Card containers */
.st-key-input_card,
.st-key-top3_card,
.main-pred-card,
.surface-card,
.empty-state-card {
    background-color: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius-card);
    padding: 1.35rem 1.5rem;
}

.st-key-input_card {
    padding: 1.35rem 1.4rem;
}

.main-pred-card {
    border-left: 5px solid var(--brand);
    margin-bottom: 1rem;
}

.st-key-top3_card {
    margin-bottom: 1rem;
}

.section-label,
.card-kicker {
    font-size: 0.875rem;
    font-weight: 600;
    color: var(--ink);
    margin: 0 0 0.55rem;
}

.helper-hint {
    font-size: 0.825rem;
    color: var(--muted);
    margin: 0.35rem 0 0.9rem;
    line-height: 1.45;
}

.divider-line {
    border: 0;
    border-top: 1px solid var(--line);
    margin: 1.15rem 0 1rem;
}

/* Textarea: prevent BaseWeb double border and keep clear keyboard focus */
div[data-testid="stTextArea"] > div {
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"] {
    border: 1px solid var(--input-line) !important;
    border-radius: var(--radius-control) !important;
    background-color: var(--card) !important;
    box-shadow: none !important;
    padding: 0 !important;
}

div[data-testid="stTextArea"] div[data-baseweb="base-input"] {
    border: none !important;
    box-shadow: none !important;
    background-color: transparent !important;
}

div[data-testid="stTextArea"] textarea {
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    background-color: transparent !important;
    color: var(--ink) !important;
    font-size: 0.95rem !important;
    line-height: 1.55 !important;
    padding: 0.7rem 0.85rem !important;
}

div[data-testid="stTextArea"] textarea::placeholder {
    color: #5d6c80 !important;
    opacity: 1 !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"]:hover {
    border-color: var(--navy) !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within {
    border-color: var(--brand) !important;
    outline: 2px solid var(--brand) !important;
    outline-offset: 2px !important;
    box-shadow: none !important;
}

/* Buttons */
div[data-testid="stButton"] > button {
    border-radius: var(--radius-control);
    font-weight: 500;
    font-size: 0.9rem;
    min-height: 2.6rem;
    padding: 0.45rem 0.9rem;
    box-shadow: none !important;
    transition: background-color 0.12s ease, border-color 0.12s ease;
}

div[data-testid="stButton"] > button[kind="primary"] {
    background-color: var(--brand);
    border: 1px solid var(--brand);
    color: #ffffff;
}

div[data-testid="stButton"] > button[kind="primary"]:hover {
    background-color: var(--brand-hover);
    border-color: var(--brand-hover);
    color: #ffffff;
}

div[data-testid="stButton"] > button[kind="secondary"] {
    background-color: var(--card);
    border: 1px solid var(--input-line);
    color: var(--ink);
}

div[data-testid="stButton"] > button[kind="secondary"]:hover {
    background-color: var(--brand-tint);
    border-color: var(--brand);
    color: var(--ink);
}

div[data-testid="stButton"] > button:focus-visible {
    outline: 2px solid var(--brand) !important;
    outline-offset: 2px !important;
    box-shadow: none !important;
}

/* Main prediction hierarchy */
.pred-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 1rem;
}

.pred-title-group {
    min-width: 0;
    flex: 1 1 220px;
}

.pred-title {
    font-size: clamp(1.35rem, 2.1vw, 1.65rem);
    font-weight: 600;
    color: var(--ink);
    line-height: 1.25;
    margin: 0 0 0.4rem;
}

.intent-code,
.rank-raw {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.78rem;
    color: var(--muted);
}

.intent-code {
    display: inline-block;
    background-color: #f1f4f8;
    border: 1px solid var(--line);
    border-radius: 5px;
    padding: 0.15rem 0.45rem;
}

.conf-readout {
    text-align: right;
    flex-shrink: 0;
}

.conf-value {
    font-size: clamp(1.65rem, 2.4vw, 2rem);
    font-weight: 600;
    color: var(--brand);
    line-height: 1.1;
    margin-bottom: 0.35rem;
    font-variant-numeric: tabular-nums;
}

.conf-tier {
    display: inline-block;
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.2rem 0.55rem;
    border-radius: 6px;
}

.tier-high {
    background-color: #e4f3ea;
    color: #135d34;
}

.tier-medium {
    background-color: #e6eff8;
    color: #0b4f8a;
}

.tier-low {
    background-color: #fdf0d5;
    color: #7c4700;
}

.conf-track {
    height: 8px;
    background-color: #e4eaf1;
    border-radius: 4px;
    overflow: hidden;
}

.conf-fill {
    height: 100%;
    background-color: var(--brand);
}

.conf-scale {
    display: flex;
    justify-content: space-between;
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 0.4rem;
}

/* Top 3 candidate rows */
.rank-list {
    margin-bottom: 0.85rem;
}

.rank-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    padding: 0.6rem 0;
    border-bottom: 1px solid var(--line);
}

.rank-row:last-child {
    border-bottom: none;
}

.rank-left {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    min-width: 0;
}

.rank-badge {
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--muted);
    width: 1.75rem;
    flex-shrink: 0;
}

.rank-badge.rank-1 {
    color: var(--brand);
}

.rank-name {
    font-weight: 600;
    font-size: 0.94rem;
    color: var(--ink);
    line-height: 1.3;
}

.rank-pct {
    font-weight: 600;
    font-size: 0.94rem;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    flex-shrink: 0;
}

/* Interpretation */
.interp-text {
    font-size: 0.95rem;
    color: var(--ink);
    line-height: 1.6;
    margin: 0;
}

/* Empty state */
.empty-state-title {
    font-size: 1.125rem;
    font-weight: 600;
    color: var(--ink);
    margin: 0 0 0.45rem;
}

.empty-state-body {
    font-size: 0.925rem;
    color: var(--muted);
    line-height: 1.55;
    margin: 0 0 1rem;
}

.empty-state-list {
    margin: 0;
    padding: 0;
    list-style: none;
    border-top: 1px solid var(--line);
}

.empty-state-list li {
    padding: 0.7rem 0;
    border-bottom: 1px solid var(--line);
    font-size: 0.9rem;
    color: var(--ink);
    line-height: 1.45;
}

.empty-state-list li:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.empty-state-list strong {
    color: var(--ink);
    font-weight: 600;
}

/* Error / alert states */
.unavailable-card {
    background-color: #fdf1f1;
    border: 1px solid #d98282;
    border-left: 5px solid #9f1d1d;
    border-radius: var(--radius-card);
    padding: 1.25rem 1.4rem;
    color: #7c1818;
}

.unavailable-title {
    font-weight: 600;
    font-size: 1rem;
    margin-bottom: 0.35rem;
}

.unavailable-body {
    margin: 0;
    font-size: 0.925rem;
    line-height: 1.5;
}

div[data-testid="stAlert"] {
    border-radius: var(--radius-control);
    margin-top: 0.85rem;
}

@media (max-width: 768px) {
    .block-container {
        padding: 0.75rem 0.9rem 2rem;
    }

    .app-header {
        padding: 1.2rem 1.2rem;
        margin-bottom: 1rem;
    }

    .st-key-input_card,
    .st-key-top3_card,
    .main-pred-card,
    .surface-card,
    .empty-state-card {
        padding: 1.1rem 1.1rem;
    }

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
        return "High confidence", "tier-high"
    if confidence_pct >= 45.0:
        return "Moderate confidence", "tier-medium"
    return "Low confidence", "tier-low"


def render_empty_state() -> None:
    """Render a structured empty state before the first classification."""
    st.markdown(
        """
<div class="empty-state-card">
<div class="card-kicker">Classification output</div>
<div class="empty-state-title">No inquiry analyzed yet</div>
<p class="empty-state-body">
Enter a customer message on the left and click Analyze, or choose one of the four example inquiries to preview the model output.
</p>
<ul class="empty-state-list">
<li><strong>Main prediction</strong> — Identifies the most likely intent across 77 banking categories alongside the model confidence score.</li>
<li><strong>Top 3 candidates</strong> — Compares the three highest-scoring intents with a probability bar chart.</li>
<li><strong>Interpretation</strong> — Summarizes the customer issue in plain operational language.</li>
</ul>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_main_prediction(result: PredictionResult) -> None:
    """Render the primary predicted banking intent and confidence indicator."""
    top = result.top_prediction
    tier_label, tier_class = _confidence_tier(top.confidence_pct)
    clamped_width = max(1.5, min(100.0, top.confidence_pct))

    st.markdown(
        f"""
<div class="main-pred-card">
<div class="card-kicker">Main prediction</div>
<div class="pred-header">
<div class="pred-title-group">
<div class="pred-title">{html.escape(top.display_name)}</div>
<span class="intent-code">{html.escape(top.raw_intent)}</span>
</div>
<div class="conf-readout">
<div class="conf-value">{top.confidence_pct:.2f}%</div>
<span class="conf-tier {tier_class}">{tier_label}</span>
</div>
</div>
<div class="conf-track" role="progressbar" aria-label="Model confidence" aria-valuenow="{top.confidence_pct:.1f}" aria-valuemin="0" aria-valuemax="100">
<div class="conf-fill" style="width: {clamped_width:.2f}%;"></div>
</div>
<div class="conf-scale">
<span>0%</span>
<span>Model confidence</span>
<span>100%</span>
</div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_top_3_predictions(result: PredictionResult) -> None:
    """Render the top 3 intent candidates with a horizontal comparison bar chart."""
    with st.container(border=True, key="top3_card"):
        rows_html = ['<div class="card-kicker">Top 3 predictions</div><div class="rank-list">']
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
        rows_html.append("</div>")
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
            x_upper = 122.0
            x_ticks = [0, 25, 50, 75, 100]
        else:
            x_upper = max(25.0, min(122.0, max_conf * 1.28))
            x_ticks = None

        color_scale = alt.Scale(
            domain=["#1", "#2", "#3"],
            range=["#0b4f8a", "#5689b8", "#9cbcd9"],
        )

        axis_kwargs = {
            "labelColor": "#4b5b70",
            "titleColor": "#4b5b70",
            "labelFont": "IBM Plex Sans",
            "titleFont": "IBM Plex Sans",
            "labelFontSize": 11,
            "titleFontSize": 12,
            "gridColor": "#e6ecf2",
            "domainColor": "#cbd5e1",
            "tickCount": 5,
        }
        if x_ticks is not None:
            axis_kwargs["values"] = x_ticks

        bars = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5, size=24)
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
                        labelColor="#0f233c",
                        labelFont="IBM Plex Sans",
                        labelFontSize=12,
                        labelLimit=165,
                        ticks=False,
                        domain=False,
                    ),
                ),
                color=alt.Color("Rank:N", scale=color_scale, legend=None),
                tooltip=[
                    alt.Tooltip("Intent:N", title="Intent"),
                    alt.Tooltip("RawIntent:N", title="Category key"),
                    alt.Tooltip("Confidence:Q", title="Confidence (%)", format=".2f"),
                ],
            )
        )

        labels = (
            alt.Chart(chart_df)
            .mark_text(
                align="left",
                baseline="middle",
                dx=7,
                color="#0f233c",
                font="IBM Plex Sans",
                fontSize=12,
                fontWeight=600,
            )
            .encode(
                x=alt.X("Confidence:Q"),
                y=alt.Y("Intent:N", sort="-x"),
                text=alt.Text("Label:N"),
            )
        )

        chart = (
            (bars + labels)
            .properties(height=138, background="transparent")
            .configure(font="IBM Plex Sans")
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(chart, width="stretch", theme=None)


def render_interpretation(result: PredictionResult) -> None:
    """Render a concise, human-understandable explanation of the predicted intent."""
    top = result.top_prediction
    st.markdown(
        f"""
<div class="surface-card">
<div class="card-kicker">What this means</div>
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
<header class="app-header">
<div class="app-header-kicker">Customer support triage</div>
<h1>Banking customer intent detection</h1>
<p>
Enter a customer banking inquiry or problem in natural language to identify the most likely of 77 banking intents and how confident the model is.
</p>
</header>
        """,
        unsafe_allow_html=True,
    )

    try:
        predictor = get_predictor()
    except ModelUnavailableError as exc:
        st.markdown(
            f"""
<div class="unavailable-card" role="alert">
<div class="unavailable-title">Trained model unavailable</div>
<p class="unavailable-body">{html.escape(str(exc))}</p>
</div>
            """,
            unsafe_allow_html=True,
        )
        return

    left_col, right_col = st.columns([1.0, 1.25], gap="large")

    with left_col:
        with st.container(border=True, key="input_card"):
            st.markdown('<div class="section-label">Customer inquiry</div>', unsafe_allow_html=True)
            st.text_area(
                label="Customer inquiry",
                key="inquiry_input",
                height=136,
                placeholder="e.g., My card was swallowed by the ATM when I tried to withdraw cash...",
                label_visibility="collapsed",
            )
            st.markdown(
                '<div class="helper-hint">Paste or type the customer message exactly as received.</div>',
                unsafe_allow_html=True,
            )

            btn_col1, btn_col2 = st.columns([1.3, 1.0], gap="small")
            with btn_col1:
                analyze_clicked = st.button("Analyze", type="primary", width="stretch")
            with btn_col2:
                st.button("Clear", type="secondary", width="stretch", on_click=_on_clear)

            warning_slot = st.empty()

            st.markdown('<hr class="divider-line" />', unsafe_allow_html=True)
            st.markdown('<div class="section-label">Try an example</div>', unsafe_allow_html=True)

            for row_start in range(0, len(EXAMPLE_INQUIRIES), 2):
                ex_cols = st.columns(2, gap="small")
                for col, (short_label, full_text) in zip(
                    ex_cols, EXAMPLE_INQUIRIES[row_start : row_start + 2]
                ):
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
            with right_col:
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
        warning_slot.warning(st.session_state["input_warning"])

    with right_col:
        result: PredictionResult | None = st.session_state.get("prediction_result")
        if result is not None:
            render_main_prediction(result)
            render_top_3_predictions(result)
            render_interpretation(result)
        else:
            render_empty_state()


if __name__ == "__main__":
    main()
