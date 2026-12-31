
import hashlib
import html
import json

import pandas as pd
import streamlit as st

from src.data.data_manager import get_active_datasets
from src.analytics.metrics import get_as_of_date
from src.intelligence.insights import generate_insights
from src.intelligence.recommendations import generate_recommendations
from src.ai.explainer import explain_recommendation
from src.ai.ollama_client import OllamaError


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Recommendations | ProductPulse",
    page_icon="💡",
    layout="wide"
)


# --------------------------------------------------
# VISUAL CONFIGURATION
# --------------------------------------------------

ACCENT = "#55C9B5"

PRIORITY_COLORS = {
    "High": "#E58B8B",
    "Medium": "#E8B65B",
    "Low": "#55C9B5"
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


def render_priority(priority):
    """Display a consistent priority indicator."""

    if priority == "High":
        st.error("High priority")

    elif priority == "Medium":
        st.warning("Medium priority")

    else:
        st.success("Low priority")


def render_evidence(evidence):
    """Display supporting evidence in a highlighted section."""

    safe_evidence = html.escape(str(evidence))

    st.markdown(
        f"""
        <div style="
            background:rgba(85,201,181,0.07);
            border-left:3px solid {ACCENT};
            border-radius:4px;
            padding:12px 15px;
            margin:6px 0 14px 0;
        ">
            {safe_evidence}
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

users, events, features = get_active_datasets()

if events.empty:

    st.warning(
        "No event data is available. Load a dataset "
        "from the Data Workspace to generate recommendations."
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

recommendations = generate_recommendations(
    insights
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.title("Product Recommendations")

    st.caption(
        "Turn product analytics into practical opportunities "
        "for improvement and informed product decisions."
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
# RECOMMENDATION OVERVIEW
# --------------------------------------------------

st.subheader("Recommendation overview")

high_priority = sum(
    item["priority"] == "High"
    for item in recommendations
)

medium_priority = sum(
    item["priority"] == "Medium"
    for item in recommendations
)

low_priority = sum(
    item["priority"] == "Low"
    for item in recommendations
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total recommendations",
    f"{len(recommendations):,}",
    help="Total actions generated from detected product insights."
)

col2.metric(
    "High priority",
    f"{high_priority:,}",
    help="Actions assigned the highest priority by the recommendation rules."
)

col3.metric(
    "Medium priority",
    f"{medium_priority:,}",
    help="Actions assigned medium priority."
)

col4.metric(
    "Low priority",
    f"{low_priority:,}",
    help="Actions assigned low priority."
)

st.caption(
    f"Recommendations generated from product data through "
    f"{as_of_date.strftime('%d %b %Y')}."
)

st.info(
    "Recommendations are generated using rule-based analytical "
    "logic. Priority, effort and potential impact are qualitative "
    "assessments, not measured business outcomes."
)

st.divider()


# --------------------------------------------------
# FILTER RECOMMENDATIONS
# --------------------------------------------------

st.subheader("Recommended actions")

if not recommendations:

    st.info(
        "No recommendations are currently available for the "
        "detected insights. Review the Product Insights page "
        "for observations generated from this dataset."
    )

else:

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        selected_priority = st.selectbox(
            "Priority",
            [
                "All priorities",
                "High",
                "Medium",
                "Low"
            ]
        )

    with filter_col2:

        selected_effort = st.selectbox(
            "Estimated effort",
            [
                "All effort levels",
                "Low",
                "Medium",
                "High"
            ]
        )

    filtered_recommendations = recommendations.copy()

    if selected_priority != "All priorities":

        filtered_recommendations = [
            item
            for item in filtered_recommendations
            if item["priority"] == selected_priority
        ]

    if selected_effort != "All effort levels":

        filtered_recommendations = [
            item
            for item in filtered_recommendations
            if item["effort"] == selected_effort
        ]


    # --------------------------------------------------
    # RECOMMENDATION CARDS
    # --------------------------------------------------

    st.caption(
        f"Showing {len(filtered_recommendations)} of "
        f"{len(recommendations)} recommendations."
    )

    if not filtered_recommendations:

        st.info(
            "No recommendations match the selected filters. "
            "Try changing the priority or effort level."
        )

    for index, recommendation in enumerate(
        filtered_recommendations,
        start=1
    ):

        with st.container(border=True):

            # ------------------------------------------
            # RECOMMENDATION HEADER
            # ------------------------------------------

            header_col1, header_col2 = st.columns([4, 1])

            with header_col1:

                st.caption(
                    recommendation["category"].upper()
                )

                st.markdown(
                    f"### {index}. {recommendation['title']}"
                )

            with header_col2:

                render_priority(
                    recommendation["priority"]
                )


            # ------------------------------------------
            # SUGGESTED ACTION
            # ------------------------------------------

            st.markdown("**Suggested action**")

            st.markdown(
                recommendation["action"]
            )


            # ------------------------------------------
            # RATIONALE
            # ------------------------------------------

            st.markdown("**Why this is recommended**")

            st.write(
                recommendation["reason"]
            )


            # ------------------------------------------
            # SUPPORTING EVIDENCE
            # ------------------------------------------

            st.markdown("**Supporting evidence**")

            render_evidence(
                recommendation["evidence"]
            )


            # ------------------------------------------
            # IMPLEMENTATION CONSIDERATIONS
            # ------------------------------------------

            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:

                st.metric(
                    "Estimated effort",
                    recommendation["effort"]
                )

            with detail_col2:

                st.metric(
                    "Potential impact",
                    recommendation["impact"]
                )

            st.markdown(
                f"**Metric to monitor:** {recommendation['metric']}"
            )


            # ------------------------------------------
            # LINKED INSIGHT
            # ------------------------------------------

            with st.expander("View linked insight"):

                st.write(
                    recommendation["linked_insight"]
                )


            # ------------------------------------------
            # AI EXPLANATION
            # ------------------------------------------

            cache_key = get_explanation_cache_key(
                recommendation,
                "recommendation"
            )

            generate_clicked = st.button(
                "Explain with ProductPulse AI",
                key=f"explain_recommendation_{cache_key[-16:]}",
                icon="✨"
            )

            if generate_clicked:

                try:

                    with st.spinner(
                        "ProductPulse AI is analysing this recommendation..."
                    ):

                        explanation = explain_recommendation(
                            recommendation
                        )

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
                        "This explanation provides additional "
                        "interpretation. It does not change the "
                        "original recommendation or guarantee "
                        "the outcome of the suggested action."
                    )


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("Understanding ProductPulse recommendations"):

    st.markdown(
        """
        **How recommendations are generated**

        Recommendations are mapped to detected insights using
        stable insight identifiers. Each rule defines a suggested
        action, rationale, priority, estimated effort and
        potential impact.

        **Priority**

        Priority represents the relative importance assigned
        to an action by the recommendation rules. It is a
        qualitative assessment rather than a measured score.

        **Estimated effort**

        Effort describes the relative implementation work
        associated with a suggested action.

        **Potential impact**

        Impact represents the anticipated opportunity associated
        with an action. It is not a guaranteed or measured result.

        **Measuring effectiveness**

        Recommendations should be evaluated by monitoring
        the relevant product metrics after implementation.

        **AI explanations**

        The optional local AI model provides additional context
        for an existing recommendation. It does not modify the
        original action, priority or supporting evidence.
        """
    )

    st.caption(
        "ProductPulse recommendations support product decision-making. "
        "Their effectiveness must be validated using subsequent "
        "product performance data."
    )
