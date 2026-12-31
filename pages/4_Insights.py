
import hashlib
import json

import pandas as pd
import streamlit as st

from src.data.data_manager import get_active_datasets
from src.analytics.metrics import get_as_of_date
from src.intelligence.insights import generate_insights
from src.ai.explainer import explain_insight
from src.ai.ollama_client import OllamaError


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Insights | ProductPulse",
    page_icon="💡",
    layout="wide"
)


# --------------------------------------------------
# VISUAL CONFIGURATION
# --------------------------------------------------

ACCENT = "#55C9B5"

SEVERITY_COLORS = {
    "Positive": "#55C9B5",
    "Attention": "#E8B65B",
    "Informational": "#8B96A5"
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_explanation_cache_key(item, item_type):
    """Create a stable cache key from the current item."""

    item_json = json.dumps(
        {
            "type": item_type,
            "content": item
        },
        sort_keys=True,
        default=str,
        ensure_ascii=False
    )

    digest = hashlib.sha256(
        item_json.encode("utf-8")
    ).hexdigest()

    return f"productpulse_ai_{item_type}_{digest}"


def render_severity(severity):
    """Display a consistent severity indicator."""

    if severity == "Positive":
        st.success("Positive signal")

    elif severity == "Attention":
        st.warning("Needs attention")

    else:
        st.info("Informational")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

users, events, features = get_active_datasets()

if events.empty:

    st.warning(
        "No event data is available. Load a dataset "
        "from the Data Workspace to generate insights."
    )

    st.stop()


events = events.copy()

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"],
    errors="coerce"
)

events = events.dropna(
    subset=["event_timestamp"]
)

if events.empty:

    st.warning(
        "No valid event timestamps were found "
        "in the active dataset."
    )

    st.stop()


as_of_date = get_as_of_date(events)

insights = generate_insights(
    users,
    events,
    features
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.title("Product Insights")

    st.caption(
        "Discover meaningful patterns, understand product "
        "performance and identify areas worth investigating."
    )

with header_col2:

    st.markdown(
        f"""
        <div style="text-align:right; padding-top:12px;">
            <div style="
                font-size:11px;
                color:#929BA6;
                font-weight:600;
                letter-spacing:0.5px;
            ">
                REPORTING DATE
            </div>
            <div style="
                font-size:15px;
                font-weight:600;
                padding-top:6px;
            ">
                {as_of_date.strftime('%d %b %Y')}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# INSIGHT SUMMARY
# --------------------------------------------------

st.subheader("Insight overview")

total_insights = len(insights)

positive = sum(
    item["severity"] == "Positive"
    for item in insights
)

attention = sum(
    item["severity"] == "Attention"
    for item in insights
)

informational = sum(
    item["severity"] == "Informational"
    for item in insights
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total insights",
    f"{total_insights:,}",
    help="Total findings identified by the analytical rules."
)

col2.metric(
    "Positive signals",
    f"{positive:,}",
    help="Findings that indicate favourable product patterns."
)

col3.metric(
    "Needs attention",
    f"{attention:,}",
    help="Findings that may warrant further investigation."
)

col4.metric(
    "Informational",
    f"{informational:,}",
    help="Additional findings about observed product behaviour."
)

st.caption(
    "Findings are generated from available product data "
    "through the reporting date."
)

st.divider()


# --------------------------------------------------
# FILTER INSIGHTS
# --------------------------------------------------

st.subheader("Detected insights")

if not insights:

    st.info(
        "No insights could be generated from the current dataset. "
        "Check the available data and its date coverage."
    )

else:

    categories = sorted({
        item["category"]
        for item in insights
    })

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        selected_category = st.selectbox(
            "Category",
            ["All categories"] + categories
        )

    with filter_col2:

        selected_severity = st.selectbox(
            "Signal type",
            [
                "All signals",
                "Positive",
                "Attention",
                "Informational"
            ]
        )

    filtered_insights = insights.copy()

    if selected_category != "All categories":

        filtered_insights = [
            item
            for item in filtered_insights
            if item["category"] == selected_category
        ]

    if selected_severity != "All signals":

        filtered_insights = [
            item
            for item in filtered_insights
            if item["severity"] == selected_severity
        ]


    # --------------------------------------------------
    # INSIGHT CARDS
    # --------------------------------------------------

    st.caption(
        f"Showing {len(filtered_insights)} of "
        f"{total_insights} detected insights."
    )

    if not filtered_insights:

        st.info(
            "No insights match the selected filters. "
            "Try changing the category or signal type."
        )

    for index, insight in enumerate(filtered_insights):

        with st.container(border=True):

            # Insight heading
            title_col, severity_col = st.columns([4, 1])

            with title_col:

                st.caption(
                    insight["category"].upper()
                )

                st.markdown(
                    f"### {insight['title']}"
                )

            with severity_col:

                render_severity(
                    insight["severity"]
                )

            # Description
            st.write(
                insight["description"]
            )

            # Supporting evidence
            st.markdown("**Supporting evidence**")

            st.markdown(
                f"""
                <div style="
                    background:rgba(85,201,181,0.07);
                    border-left:3px solid {ACCENT};
                    border-radius:4px;
                    padding:12px 15px;
                    margin:6px 0 14px 0;
                ">
                    {insight["evidence"]}
                </div>
                """,
                unsafe_allow_html=True
            )

            # AI explanation
            cache_key = get_explanation_cache_key(
                insight,
                "insight"
            )

            button_col, status_col = st.columns([2, 3])

            with button_col:

                generate_clicked = st.button(
                    "Explain with ProductPulse AI",
                    key=f"explain_insight_{cache_key[-16:]}",
                    icon="✨"
                )

            if generate_clicked:

                try:

                    with st.spinner(
                        "ProductPulse AI is analysing this insight..."
                    ):

                        explanation = explain_insight(insight)

                    st.session_state[cache_key] = explanation

                except OllamaError as exc:

                    st.warning(
                        "The AI explanation could not be generated. "
                        "Check that Ollama is running and try again."
                    )

                    st.caption(str(exc))

            if cache_key in st.session_state:

                with st.expander(
                    "AI-generated explanation",
                    expanded=True
                ):

                    st.markdown(
                        st.session_state[cache_key]
                    )

                    st.caption(
                        "Generated locally using Qwen3. "
                        "This explanation interprets the existing "
                        "analytical finding; it does not replace "
                        "the supporting evidence."
                    )


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("Understanding ProductPulse insights"):

    st.markdown(
        """
        **How insights are identified**

        ProductPulse uses deterministic, rule-based analytical
        logic to identify patterns in feature adoption, user
        engagement, activity trends and cohort retention.

        **Supporting evidence**

        Each insight is generated from calculated metrics and
        includes evidence describing the observed pattern.

        **Signal classification**

        - Positive: an observed favourable product pattern.
        - Attention: a finding that may warrant investigation.
        - Informational: an additional observation about product behaviour.

        Severity is a classification of the analytical signal.
        It is not a statistical significance or confidence score.

        **AI explanations**

        The optional local AI model interprets an existing insight.
        It does not calculate, modify or replace the underlying metrics.

        **Data limitations**

        Observed patterns do not establish causation. The built-in
        dataset contains synthetic demonstration data rather than
        real customer activity.
        """
    )
