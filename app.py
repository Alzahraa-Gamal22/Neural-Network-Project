"""Standalone Streamlit application for Banking Customer Intent Detection."""

from __future__ import annotations

import html

import streamlit as st

from predictor import (
    BankingIntentPredictor,
    InvalidInputError,
    ModelUnavailableError,
    PredictionResult,
)

st.set_page_config(
    page_title="Banking Customer Intent Detection",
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
    """Apply a centered, single-column banking dashboard theme."""
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');

:root {
    --navy: #0f233c;
    --navy-sub: #d6e2f0;
    --blue: #165ba3;
    --blue-hover: #114882;
    --blue-soft: #edf4fb;
    --blue-mid: #4e84bd;
    --blue-light: #93b7dc;
    --bg: #f3f5f8;
    --surface: #ffffff;
    --surface-subtle: #eef2f6;
    --ink: #0f233c;
    --muted: #4a5a70;
    --border: #dbe2eb;
    --control-border: #78889e;
    --radius-card: 12px;
    --radius-control: 8px;
    --shadow-card: 0 1px 3px rgba(15, 35, 60, 0.05), 0 4px 12px rgba(15, 35, 60, 0.04);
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
    max-width: 840px;
    padding: 1.5rem 1.25rem 3rem;
}

/* Header */
.app-header {
    background-color: var(--navy);
    border-bottom: 4px solid var(--blue);
    border-radius: var(--radius-card);
    padding: 1.75rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--shadow-card);
}

.app-header h1 {
    color: #ffffff;
    font-size: clamp(1.45rem, 2.8vw, 1.9rem);
    font-weight: 600;
    line-height: 1.25;
    letter-spacing: -0.01em;
    margin: 0 0 0.5rem;
    padding: 0;
}

.app-header p {
    color: var(--navy-sub);
    font-size: 0.95rem;
    line-height: 1.55;
    margin: 0;
}

/* Card containers */
.st-key-input_card,
.results-card,
.empty-card {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-card);
    box-shadow: var(--shadow-card);
    padding: 1.5rem 1.65rem;
    margin-bottom: 1.25rem;
}

.section-heading {
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--ink);
    margin: 0 0 0.65rem;
}

.sub-heading {
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--muted);
    margin: 0 0 0.6rem;
}

.input-hint {
    font-size: 0.82rem;
    color: var(--muted);
    margin: 0.4rem 0 0.95rem;
}

.section-divider {
    border: 0;
    border-top: 1px solid var(--border);
    margin: 1.15rem 0 1rem;
}

/* Textarea: single clean border */
div[data-testid="stTextArea"] > div {
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"] {
    border: 1px solid var(--control-border) !important;
    border-radius: var(--radius-control) !important;
    background-color: var(--surface) !important;
    box-shadow: none !important;
    padding: 0 !important;
}

div[data-testid="stTextArea"] div[data-baseweb="base-input"] {
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
}

div[data-testid="stTextArea"] textarea {
    border: none !important;
    box-shadow: none !important;
    outline: none !important;
    background: transparent !important;
    color: var(--ink) !important;
    font-size: 0.95rem !important;
    line-height: 1.55 !important;
    padding: 0.75rem 0.9rem !important;
}

div[data-testid="stTextArea"] textarea::placeholder {
    color: #5c6c82 !important;
    opacity: 1 !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"]:hover {
    border-color: var(--navy) !important;
}

div[data-testid="stTextArea"] div[data-baseweb="textarea"]:focus-within {
    border-color: var(--blue) !important;
    outline: 2px solid var(--blue) !important;
    outline-offset: 2px !important;
}

/* Buttons */
div[data-testid="stButton"] > button {
    border-radius: var(--radius-control);
    font-weight: 500;
    font-size: 0.9rem;
    min-height: 2.6rem;
    padding: 0.45rem 0.85rem;
    box-shadow: none !important;
    transition: background-color 0.12s ease, border-color 0.12s ease;
}

div[data-testid="stButton"] > button[kind="primary"] {
    background-color: var(--blue);
    border: 1px solid var(--blue);
    color: #ffffff;
}

div[data-testid="stButton"] > button[kind="primary"]:hover {
    background-color: var(--blue-hover);
    border-color: var(--blue-hover);
    color: #ffffff;
}

div[data-testid="stButton"] > button[kind="secondary"] {
    background-color: var(--surface);
    border: 1px solid var(--control-border);
    color: var(--ink);
}

div[data-testid="stButton"] > button[kind="secondary"]:hover {
    background-color: var(--blue-soft);
    border-color: var(--blue);
    color: var(--ink);
}

div[data-testid="stButton"] > button:focus-visible {
    outline: 2px solid var(--blue) !important;
    outline-offset: 2px !important;
}

/* Classification report */
.report-kicker {
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
    margin: 0 0 0.75rem;
}

.primary-result {
    border-left: 4px solid var(--blue);
    padding-left: 1rem;
}

.pred-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 0.95rem;
}

.pred-title-wrap {
    min-width: 0;
    flex: 1 1 260px;
}

.pred-title {
    font-size: clamp(1.35rem, 2.4vw, 1.65rem);
    font-weight: 600;
    color: var(--ink);
    line-height: 1.25;
    margin: 0 0 0.4rem;
}

.intent-code {
    display: inline-block;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.78rem;
    color: var(--muted);
    background-color: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 5px;
    padding: 0.15rem 0.45rem;
}

.conf-readout {
    text-align: right;
    flex-shrink: 0;
}

.conf-value {
    font-size: clamp(1.7rem, 2.6vw, 2.05rem);
    font-weight: 600;
    color: var(--blue);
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
    background-color: var(--blue-soft);
    color: var(--blue);
}

.tier-low {
    background-color: #fdf0d5;
    color: #7c4700;
}

.conf-track {
    height: 9px;
    background-color: var(--surface-subtle);
    border-radius: 5px;
    overflow: hidden;
}

.conf-fill {
    height: 100%;
    background-color: var(--blue);
    border-radius: 5px;
}

.conf-scale {
    display: flex;
    justify-content: space-between;
    font-size: 0.75rem;
    color: var(--muted);
    margin-top: 0.38rem;
}

.report-divider {
    border: 0;
    border-top: 1px solid var(--border);
    margin: 1.35rem 0;
}

/* Top 3 probability bars */
.top3-list {
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
}

.top3-item-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.75rem;
    margin-bottom: 0.35rem;
}

.top3-label-group {
    display: flex;
    align-items: baseline;
    gap: 0.55rem;
    min-width: 0;
    flex-wrap: wrap;
}

.top3-rank {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--muted);
    min-width: 1.5rem;
}

.top3-rank.rank-1 {
    color: var(--blue);
}

.top3-name {
    font-size: 0.94rem;
    font-weight: 600;
    color: var(--ink);
}

.top3-raw {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.76rem;
    color: var(--muted);
}

.top3-pct {
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
    flex-shrink: 0;
}

.prob-track {
    height: 8px;
    background-color: var(--surface-subtle);
    border-radius: 4px;
    overflow: hidden;
}

.prob-fill-1 {
    height: 100%;
    background-color: var(--blue);
    border-radius: 4px;
}

.prob-fill-2 {
    height: 100%;
    background-color: var(--blue-mid);
    border-radius: 4px;
}

.prob-fill-3 {
    height: 100%;
    background-color: var(--blue-light);
    border-radius: 4px;
}

/* Interpretation */
.interp-text {
    font-size: 0.95rem;
    color: var(--ink);
    line-height: 1.6;
    margin: 0;
}

/* Empty state */
.empty-card {
    padding: 1.25rem 1.5rem;
}

.empty-title {
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--ink);
    margin: 0 0 0.3rem;
}

.empty-desc {
    font-size: 0.88rem;
    color: var(--muted);
    line-height: 1.5;
    margin: 0;
}

/* Error / alert states */
.unavailable-card {
    background-color: #fdf1f1;
    border: 1px solid #d98282;
    border-left: 4px solid #9f1d1d;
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
    font-size: 0.92rem;
    line-height: 1.5;
}

div[data-testid="stAlert"] {
    border-radius: var(--radius-control);
    margin-top: 0.85rem;
}

@media (max-width: 640px) {
    .block-container {
        padding: 0.9rem 0.85rem 2.25rem;
    }

    .app-header {
        padding: 1.25rem 1.25rem;
    }

    .st-key-input_card,
    .results-card,
    .empty-card {
        padding: 1.15rem 1.15rem;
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
    """Render a compact empty state below the inquiry form before first analysis."""
    st.markdown(
        """
<div class="empty-card">
<div class="empty-title">Classification results</div>
<p class="empty-desc">
Enter a customer inquiry above and select <strong>Analyze</strong>, or choose one of the example inquiries, to view the predicted intent, model confidence, top 3 candidates, and interpretation.
</p>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_classification_results(result: PredictionResult) -> None:
    """Render the full classification report below the customer inquiry section."""
    top = result.top_prediction
    tier_label, tier_class = _confidence_tier(top.confidence_pct)
    clamped_width = max(1.5, min(100.0, top.confidence_pct))

    top3_rows: list[str] = []
    for item in result.top_3:
        bar_width = max(1.0, min(100.0, item.confidence_pct))
        top3_rows.append(
            f'<div class="top3-item">'
            f'<div class="top3-item-header">'
            f'<div class="top3-label-group">'
            f'<span class="top3-rank rank-{item.rank}">#{item.rank}</span>'
            f'<span class="top3-name">{html.escape(item.display_name)}</span>'
            f'<span class="top3-raw">{html.escape(item.raw_intent)}</span>'
            f'</div>'
            f'<span class="top3-pct">{item.confidence_pct:.2f}%</span>'
            f'</div>'
            f'<div class="prob-track" role="progressbar" aria-label="{html.escape(item.display_name)} probability" aria-valuenow="{item.confidence_pct:.1f}" aria-valuemin="0" aria-valuemax="100">'
            f'<div class="prob-fill-{item.rank}" style="width: {bar_width:.2f}%;"></div>'
            f'</div>'
            f'</div>'
        )

    st.markdown(
        f"""
<section class="results-card" aria-label="Classification results">
<div class="report-kicker">Classification report</div>

<div class="primary-result">
<div class="section-heading">Predicted banking intent</div>
<div class="pred-header">
<div class="pred-title-wrap">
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

<hr class="report-divider" />

<div class="section-heading">Top 3 predicted intents</div>
<div class="top3-list">
{''.join(top3_rows)}
</div>

<hr class="report-divider" />

<div class="section-heading">Interpretation</div>
<p class="interp-text">{html.escape(top.description)}</p>
</section>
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
<h1>Banking Customer Intent Detection</h1>
<p>
Enter a customer banking inquiry or problem in natural language to classify it across 77 banking intent categories and review model confidence.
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

    with st.container(border=True, key="input_card"):
        st.markdown('<div class="section-heading">Customer inquiry</div>', unsafe_allow_html=True)
        st.text_area(
            label="Customer inquiry",
            key="inquiry_input",
            height=140,
            placeholder="e.g., My card was swallowed by the ATM when I tried to withdraw cash...",
            label_visibility="collapsed",
        )
        st.markdown(
            '<div class="input-hint">Describe the customer issue in plain text to evaluate intent probabilities.</div>',
            unsafe_allow_html=True,
        )

        btn_col1, btn_col2, _ = st.columns([1.15, 0.95, 2.9], gap="small")
        with btn_col1:
            analyze_clicked = st.button("Analyze", type="primary", width="stretch")
        with btn_col2:
            st.button("Clear", type="secondary", width="stretch", on_click=_on_clear)

        warning_slot = st.empty()

        st.markdown('<hr class="section-divider" />', unsafe_allow_html=True)
        st.markdown('<div class="sub-heading">Try an example</div>', unsafe_allow_html=True)
        ex_cols = st.columns(len(EXAMPLE_INQUIRIES), gap="small")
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
        warning_slot.warning(st.session_state["input_warning"])

    result: PredictionResult | None = st.session_state.get("prediction_result")
    if result is not None:
        render_classification_results(result)
    else:
        render_empty_state()


if __name__ == "__main__":
    main()
