
import streamlit as st
import plotly.express as px
import pandas as pd

from src.ui.theme import apply_productpulse_theme

from src.data.data_manager import get_active_datasets

from src.analytics.metrics import (
    get_as_of_date,
    calculate_active_users,
    calculate_daily_active_users,
    calculate_engagement_metrics,
)

from src.analytics.retention import (
    calculate_monthly_retention,
    get_cohort_summary,
)

from src.analytics.segmentation import (
    calculate_user_segments,
    get_segment_summary,
)


# --------------------------------------------------
# SHARED VISUAL THEME
# --------------------------------------------------

apply_productpulse_theme()


# --------------------------------------------------
# LOAD ACTIVE DATASET
# --------------------------------------------------

users, events, features = get_active_datasets()

if events.empty:
    st.title("Product Overview")
    st.warning(
        "The active dataset contains no events. "
        "Load a dataset through Data Workspace to continue."
    )
    st.stop()

events = events.copy()

events["event_timestamp"] = pd.to_datetime(
    events["event_timestamp"],
    errors="coerce",
)

events = events.dropna(
    subset=["event_timestamp"]
)

if events.empty:
    st.title("Product Overview")
    st.warning(
        "No valid event timestamps were found in the active dataset."
    )
    st.stop()


# --------------------------------------------------
# REPORTING DATE
# --------------------------------------------------

as_of_date = get_as_of_date(events)

first_event_date = (
    events["event_timestamp"].min().normalize()
)


# --------------------------------------------------
# CALCULATE ANALYTICS
# --------------------------------------------------

active_metrics = calculate_active_users(
    events,
    as_of_date,
)

engagement = calculate_engagement_metrics(
    events,
    as_of_date,
)

daily_activity = calculate_daily_active_users(
    events,
    days=30,
    as_of_date=as_of_date,
)

segments = calculate_user_segments(
    users,
    events,
    as_of_date,
)

segment_summary = get_segment_summary(
    segments
)

retention_matrix = calculate_monthly_retention(
    users,
    events,
    as_of_date=as_of_date,
)

retention_summary = get_cohort_summary(
    retention_matrix
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns(
    [4, 1],
    vertical_alignment="center",
)

with header_col1:

    st.title("Product Overview")

    st.caption(
        "Monitor product health, understand user activity "
        "and evaluate engagement trends."
    )

with header_col2:

    st.caption("REPORTING PERIOD")

    st.markdown(
        f"**{as_of_date.strftime('%d %b %Y')}**"
    )

st.caption(
    f"Dataset coverage: {first_event_date.strftime('%d %b %Y')} "
    f"— {as_of_date.strftime('%d %b %Y')}"
)


# --------------------------------------------------
# PRODUCT HEALTH KPI CARDS
# --------------------------------------------------

st.subheader("Product health")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        "Daily Active Users",
        f"{active_metrics['DAU']:,}",
        help=(
            "Unique users who used at least one product "
            "feature on the latest dataset day."
        ),
    )

with kpi2:
    st.metric(
        "Weekly Active Users",
        f"{active_metrics['WAU']:,}",
        help=(
            "Unique users who used at least one product "
            "feature in the latest 7 days."
        ),
    )

with kpi3:
    st.metric(
        "Monthly Active Users",
        f"{active_metrics['MAU']:,}",
        help=(
            "Unique users who used at least one product "
            "feature in the latest 30 days."
        ),
    )

with kpi4:
    st.metric(
        "Sessions per Active User",
        f"{engagement['sessions_per_active_user']:.2f}",
        help=(
            "Engaged sessions divided by unique feature-engaged "
            "users over the latest 30 days."
        ),
    )


st.divider()


# --------------------------------------------------
# ACTIVITY AND RETENTION
# --------------------------------------------------

st.subheader("Engagement and retention")

activity_col, retention_col = st.columns(
    [1.8, 1],
    gap="large",
)

with activity_col:

    with st.container(border=True):

        st.markdown("#### Daily active users")

        st.caption(
            "Daily feature-engaged users over the latest 30 days."
        )

        plotly_template = (
            "plotly_dark"
            if st.get_option("theme.base") == "dark"
            else "plotly_white"
        )

        fig_activity = px.area(
            daily_activity,
            x="date",
            y="active_users",
            template=plotly_template,
            color_discrete_sequence=["#55C9B5"],
            labels={
                "date": "Date",
                "active_users": "Active users",
            },
        )

        fig_activity.update_traces(
            line=dict(
                width=2.5,
                color="#55C9B5",
            ),
            fill="tozeroy",
            fillcolor="rgba(85, 201, 181, 0.13)",
            hovertemplate=(
                "%{x|%d %b %Y}<br>"
                "<b>%{y:,}</b> active users"
                "<extra></extra>"
            ),
        )

        fig_activity.update_layout(
            height=350,
            margin=dict(
                l=10,
                r=10,
                t=15,
                b=10,
            ),
            showlegend=False,
            hovermode="x unified",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(
                family="Arial, sans-serif",
                size=12,
            ),
            xaxis=dict(
                showgrid=False,
                zeroline=False,
                title=None,
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor="rgba(128,128,128,0.14)",
                zeroline=False,
                title=None,
            ),
        )

        st.plotly_chart(
            fig_activity,
            width="stretch",
            config={
                "displayModeBar": False,
                "responsive": True,
            },
        )


with retention_col:

    with st.container(border=True):

        st.markdown("#### User retention")

        st.caption(
            "Average retention across cohorts with available data."
        )

        st.metric(
            "Month 1 retention",
            f"{retention_summary['average_month_1_retention']:.2f}%",
        )

        st.metric(
            "Month 3 retention",
            f"{retention_summary['average_month_3_retention']:.2f}%",
        )

        st.metric(
            "Cohorts analysed",
            retention_summary["total_cohorts"],
        )

        st.divider()

        st.caption(
            "Retention measures the percentage of a signup cohort "
            "that performs at least one feature-usage event in a "
            "subsequent calendar month. Month 0 is excluded."
        )


st.divider()


# --------------------------------------------------
# USER SEGMENTATION
# --------------------------------------------------

st.subheader("User segmentation")

st.caption(
    "Distribution based on distinct feature-usage days "
    "during the latest 30-day period."
)

segment_chart_col, segment_table_col = st.columns(
    [1, 1.4],
    gap="large",
)

with segment_chart_col:

    with st.container(border=True):

        st.markdown("#### Segment distribution")

        segment_colors = {
            "Power User": "#55C9B5",
            "Regular User": "#3985E8",
            "Casual User": "#E8B45B",
            "Inactive User": "#84909D",
        }

        segment_order = [
            "Power User",
            "Regular User",
            "Casual User",
            "Inactive User",
        ]

        fig_segments = px.pie(
            segment_summary,
            names="segment",
            values="users",
            hole=0.68,
            category_orders={
                "segment": segment_order,
            },
            color="segment",
            color_discrete_map=segment_colors,
            template=plotly_template,
        )

        fig_segments.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "%{value:,} users<br>"
                "%{percent}"
                "<extra></extra>"
            ),
            marker=dict(
                line=dict(
                    color="rgba(128,128,128,0.12)",
                    width=2,
                )
            ),
        )

        fig_segments.update_layout(
            height=330,
            margin=dict(
                l=10,
                r=10,
                t=10,
                b=10,
            ),
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.12,
                xanchor="center",
                x=0.5,
                font=dict(size=11),
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
        )

        st.plotly_chart(
            fig_segments,
            width="stretch",
            config={
                "displayModeBar": False,
                "responsive": True,
            },
        )


with segment_table_col:

    with st.container(border=True):

        st.markdown("#### Segment breakdown")

        display_summary = segment_summary[
            ["segment", "users", "percentage"]
        ].copy()

        display_summary.columns = [
            "User segment",
            "Users",
            "Share (%)",
        ]

        st.dataframe(
            display_summary,
            hide_index=True,
            width="stretch",
            height=260,
        )

        inactive_users = int(
            segment_summary.loc[
                segment_summary["segment"] == "Inactive User",
                "users",
            ].sum()
        )

        st.metric(
            "Inactive users",
            f"{inactive_users:,}",
            help=(
                "Users with no feature usage during "
                "the latest 30 days."
            ),
        )


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("Understanding these metrics"):

    st.markdown(
        """
        **Active users**

        DAU, WAU and MAU represent unique users who performed
        at least one feature-usage event within their respective
        reporting windows.

        **Sessions per active user**

        This measures the average number of engaged sessions
        per unique feature-engaged user over the latest 30 days.

        **User segments**

        - Power User: feature usage on at least 10 distinct days.
        - Regular User: feature usage on 4–9 distinct days.
        - Casual User: feature usage on 1–3 distinct days.
        - Inactive User: no feature usage during the period.

        **Retention**

        Retention is calculated using signup-month cohorts.
        A user is retained when they perform at least one
        feature-usage event in a subsequent calendar month.

        These metrics describe observed product activity.
        They do not independently establish user satisfaction,
        product quality or the causes behind engagement patterns.
        """
    )
