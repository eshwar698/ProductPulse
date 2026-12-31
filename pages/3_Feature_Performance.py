
import streamlit as st
import pandas as pd
import plotly.express as px

from src.data.data_manager import get_active_datasets
from src.analytics.funnel import calculate_funnel
from src.analytics.metrics import calculate_feature_adoption


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Feature Performance | ProductPulse",
    page_icon="📈",
    layout="wide"
)


# --------------------------------------------------
# VISUAL CONFIGURATION
# --------------------------------------------------

ACCENT = "#55C9B5"

CHART_COLORS = [
    "#55C9B5",
    "#438FE5",
    "#E8B65B",
    "#8B96A5",
    "#A78BFA",
    "#E58B8B"
]

TEXT_COLOR = "#E8EDF2"


def style_chart(fig, height=360):
    """Apply consistent ProductPulse chart styling."""

    fig.update_layout(
        height=height,
        margin=dict(l=15, r=25, t=25, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="sans serif",
            color=TEXT_COLOR,
            size=12
        ),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#1B2229",
            font_color=TEXT_COLOR
        )
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(139,150,165,0.12)",
        zeroline=False
    )

    fig.update_yaxes(
        showgrid=False,
        zeroline=False
    )

    return fig


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns([4, 1])

with header_col1:

    st.title("Feature Performance")

    st.caption(
        "Evaluate feature adoption, usage patterns and "
        "engagement across your product."
    )

with header_col2:

    st.markdown(
        """
        <div style="text-align:right; padding-top:12px;">
            <div style="font-size:11px; color:#929BA6;
                        font-weight:600; letter-spacing:0.5px;">
                REPORTING DATE
            </div>
            <div style="font-size:15px; font-weight:600;
                        padding-top:6px;">
                Feature analysis
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

users, events, features = get_active_datasets()

users = users.copy()
events = events.copy()
features = features.copy()

if events.empty:
    st.warning(
        "No event data is available. Load a dataset "
        "from the Data Workspace."
    )
    st.stop()

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"],
    errors="coerce"
)

users["signup_date"] = pd.to_datetime(
    users["signup_date"],
    errors="coerce"
)

features["release_date"] = pd.to_datetime(
    features["release_date"],
    errors="coerce"
)

events = events.dropna(
    subset=["event_timestamp"]
)

if events.empty:
    st.warning(
        "No valid event timestamps were found."
    )
    st.stop()

as_of_date = events["event_timestamp"].max().normalize()


# --------------------------------------------------
# FEATURE USAGE DATA
# --------------------------------------------------

feature_events = events[
    events["event_type"] == "feature_used"
].copy()

feature_activity = feature_events.merge(
    users[
        [
            "user_id",
            "subscription_plan",
            "country",
            "device_type"
        ]
    ],
    on="user_id",
    how="left"
)


# --------------------------------------------------
# FEATURE PERFORMANCE CALCULATIONS
# --------------------------------------------------

feature_summary = calculate_feature_adoption(
    users,
    events,
    features,
    as_of_date=as_of_date
)

if not feature_summary.empty:

    feature_summary["release_date"] = pd.to_datetime(
        feature_summary["release_date"],
        errors="coerce"
    )

    feature_summary = feature_summary[
        feature_summary["release_date"].notna()
        & (
            feature_summary["release_date"]
            <= as_of_date
        )
    ].copy()


# --------------------------------------------------
# FEATURE OVERVIEW
# --------------------------------------------------

st.subheader("Feature overview")

total_features = len(feature_summary)

most_adopted = (
    feature_summary.loc[
        feature_summary["adopted_users"].idxmax(),
        "feature_name"
    ]
    if total_features else "N/A"
)

total_feature_events = (
    int(feature_summary["usage_events"].sum())
    if total_features else 0
)

overview_col1, overview_col2, overview_col3 = st.columns(3)

overview_col1.metric(
    "Released features",
    f"{total_features:,}",
    help="Features released on or before the reporting date."
)

overview_col2.metric(
    "Feature interactions",
    f"{total_feature_events:,}",
    help="Total recorded feature usage events."
)

overview_col3.metric(
    "Most adopted feature",
    most_adopted,
    help="Released feature with the highest number of adopting users."
)

st.caption(
    f"Analysis based on available event data through "
    f"{as_of_date.strftime('%d %b %Y')}."
)

st.divider()


# --------------------------------------------------
# FEATURE ADOPTION AND USAGE
# --------------------------------------------------

st.subheader("Adoption and usage")

st.caption(
    "Compare how widely features have been adopted "
    "and how frequently they are used."
)

adoption_col, usage_col = st.columns(2)

if not feature_summary.empty:

    with adoption_col:

        st.markdown("#### Feature adoption")

        st.caption(
            "Percentage of eligible users who have used "
            "each released feature at least once."
        )

        adoption_data = feature_summary.sort_values(
            "adoption_rate",
            ascending=True
        )

        fig_adoption = px.bar(
            adoption_data,
            x="adoption_rate",
            y="feature_name",
            orientation="h",
            color_discrete_sequence=[ACCENT],
            text="adoption_rate",
            labels={
                "adoption_rate": "Adoption rate (%)",
                "feature_name": "Feature"
            }
        )

        fig_adoption.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "%{y}<br>"
                "Adoption: %{x:.2f}%"
                "<extra></extra>"
            )
        )

        fig_adoption = style_chart(
            fig_adoption,
            height=350
        )

        fig_adoption.update_layout(
            showlegend=False,
            margin=dict(l=10, r=55, t=20, b=15)
        )

        st.plotly_chart(
            fig_adoption,
            width="stretch"
        )

    with usage_col:

        st.markdown("#### Usage volume")

        st.caption(
            "Total recorded feature interactions since release."
        )

        usage_data = feature_summary.sort_values(
            "usage_events",
            ascending=True
        )

        fig_usage = px.bar(
            usage_data,
            x="usage_events",
            y="feature_name",
            orientation="h",
            color_discrete_sequence=["#438FE5"],
            text="usage_events",
            labels={
                "usage_events": "Usage events",
                "feature_name": "Feature"
            }
        )

        fig_usage.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "%{y}<br>"
                "Usage events: %{x:,}"
                "<extra></extra>"
            )
        )

        fig_usage = style_chart(
            fig_usage,
            height=350
        )

        fig_usage.update_layout(
            showlegend=False,
            margin=dict(l=10, r=55, t=20, b=15)
        )

        st.plotly_chart(
            fig_usage,
            width="stretch"
        )

else:

    st.info(
        "No released features are available for "
        "adoption and usage analysis."
    )


st.divider()


# --------------------------------------------------
# FEATURE PERFORMANCE TABLE
# --------------------------------------------------

st.subheader("Feature performance breakdown")

st.caption(
    "A detailed comparison of adoption, usage volume "
    "and activity across released features."
)

if not feature_summary.empty:

    display_features = feature_summary[
        [
            "feature_name",
            "category",
            "release_date",
            "adopted_users",
            "usage_events",
            "sessions",
            "adoption_rate",
            "events_per_user"
        ]
    ].copy()

    display_features.columns = [
        "Feature",
        "Category",
        "Release date",
        "Adopted users",
        "Usage events",
        "Sessions",
        "Adoption rate (%)",
        "Events per user"
    ]

    display_features["Release date"] = (
        pd.to_datetime(
            display_features["Release date"]
        ).dt.strftime("%d %b %Y")
    )

    display_features["Adoption rate (%)"] = (
        display_features["Adoption rate (%)"].round(2)
    )

    display_features["Events per user"] = (
        display_features["Events per user"].round(2)
    )

    st.dataframe(
        display_features,
        hide_index=True,
        width="stretch",
        height=min(
            400,
            48 + len(display_features) * 36
        )
    )

else:

    st.info(
        "No feature performance records are available."
    )


st.divider()


# --------------------------------------------------
# SUBSCRIPTION PLAN ANALYSIS
# --------------------------------------------------

st.subheader("Feature usage by subscription plan")

st.caption(
    "Compare recorded feature interactions across "
    "different subscription plans."
)

if not feature_activity.empty and not features.empty:

    plan_activity = feature_activity.merge(
        features[
            [
                "feature_name",
                "release_date"
            ]
        ],
        on="feature_name",
        how="inner"
    )

    plan_activity = plan_activity[
        plan_activity["release_date"].notna()
        & (
            plan_activity["event_timestamp"]
            >= plan_activity["release_date"]
        )
        & (
            plan_activity["event_timestamp"]
            < as_of_date + pd.Timedelta(days=1)
        )
    ]

    plan_usage = (
        plan_activity.groupby(
            [
                "feature_name",
                "subscription_plan"
            ]
        )
        .agg(
            unique_users=("user_id", "nunique"),
            usage_events=("event_id", "count")
        )
        .reset_index()
    )

    if not plan_usage.empty:

        fig_plan = px.bar(
            plan_usage,
            x="feature_name",
            y="usage_events",
            color="subscription_plan",
            barmode="group",
            color_discrete_sequence=CHART_COLORS,
            labels={
                "feature_name": "Feature",
                "usage_events": "Usage events",
                "subscription_plan": "Subscription plan"
            },
            hover_data={
                "unique_users": True,
                "usage_events": True
            }
        )

        fig_plan.update_traces(
            hovertemplate=(
                "Feature: %{x}<br>"
                "Usage events: %{y:,}<br>"
                "Unique users: %{customdata[0]:,}"
                "<extra></extra>"
            )
        )

        fig_plan = style_chart(
            fig_plan,
            height=390
        )

        fig_plan.update_layout(
            barmode="group",
            legend_title_text="Subscription plan"
        )

        st.plotly_chart(
            fig_plan,
            width="stretch"
        )

    else:

        st.info(
            "No eligible feature usage by subscription "
            "plan was found."
        )

else:

    st.info(
        "Subscription plan usage data is unavailable."
    )


st.divider()


# --------------------------------------------------
# PRODUCT ENGAGEMENT STAGES
# --------------------------------------------------

st.subheader("Product engagement stages")

st.caption(
    "Explore the number of unique users recorded at "
    "different levels of product engagement."
)

funnel = calculate_funnel(
    users,
    events
)

if not funnel.empty:

    stage_col1, stage_col2 = st.columns([3, 2])

    with stage_col1:

        chart_data = funnel.sort_values(
            "users",
            ascending=True
        )

        max_users = max(
            int(chart_data["users"].max()),
            1
        )

        fig_funnel = px.bar(
            chart_data,
            x="users",
            y="stage",
            orientation="h",
            text="users",
            color_discrete_sequence=[ACCENT],
            labels={
                "users": "Unique users",
                "stage": "Engagement stage"
            }
        )

        fig_funnel.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "%{y}<br>"
                "Unique users: %{x:,}"
                "<extra></extra>"
            )
        )

        fig_funnel = style_chart(
            fig_funnel,
            height=350
        )

        fig_funnel.update_layout(
            showlegend=False,
            margin=dict(l=10, r=55, t=20, b=15),
            xaxis=dict(
                range=[0, max_users * 1.15],
                title="Unique users"
            )
        )

        st.plotly_chart(
            fig_funnel,
            width="stretch"
        )

    with stage_col2:

        st.markdown("#### Stage breakdown")

        display_funnel = funnel.rename(
            columns={
                "stage": "Engagement stage",
                "users": "Unique users",
                "conversion_from_signup": (
                    "Share of registered users (%)"
                )
            }
        ).copy()

        display_funnel[
            "Share of registered users (%)"
        ] = display_funnel[
            "Share of registered users (%)"
        ].map(
            lambda value: f"{value:.2f}%"
        )

        st.dataframe(
            display_funnel,
            hide_index=True,
            width="stretch",
            height=210
        )

else:

    st.info(
        "No product engagement stage data is available."
    )


st.caption(
    "Engagement stages represent independent user populations, "
    "not a strictly sequential conversion funnel. Each percentage "
    "is calculated independently against registered users."
)


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("Understanding feature performance metrics"):

    st.markdown(
        """
        **Feature adoption**

        The percentage of eligible registered users who have
        used a released feature at least once.

        **Feature usage volume**

        The total number of recorded feature usage events.
        This measures interaction volume, not the number of
        distinct users.

        **Events per user**

        Average recorded feature interactions among users
        who adopted the feature.

        **Subscription plan comparison**

        Compares recorded feature interactions across subscription
        plans. Higher event volume does not necessarily mean
        higher adoption because the size of each plan's user
        population may differ.

        **Product engagement stages**

        Signup, login, feature usage and repeat usage are
        independently calculated user populations. They should
        not be interpreted as a sequential conversion funnel.
        """
    )

    st.caption(
        "Feature adoption and usage describe observed behaviour. "
        "They do not establish user satisfaction, feature quality "
        "or the reasons behind adoption."
    )
