
import streamlit as st
import pandas as pd
import plotly.express as px

from src.ui.theme import apply_productpulse_theme

from src.data.data_manager import get_active_datasets

from src.analytics.segmentation import (
    calculate_user_segments,
    get_segment_summary,
)

from src.analytics.retention import (
    calculate_monthly_retention,
)


# --------------------------------------------------
# SHARED VISUAL THEME
# --------------------------------------------------

apply_productpulse_theme()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

users, events, features = get_active_datasets()

if events.empty:
    st.title("User Behaviour")
    st.warning(
        "No event data is available. Load a dataset containing "
        "valid events from the Data Workspace."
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
    st.title("User Behaviour")
    st.warning(
        "No valid event timestamps were found in the active dataset."
    )
    st.stop()

as_of_date = events["event_timestamp"].max().normalize()


# --------------------------------------------------
# CALCULATE USER ANALYTICS
# --------------------------------------------------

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

total_users = len(segments)

active_users = int(
    (segments["active_days"] > 0).sum()
)

inactive_users = total_users - active_users

power_users = int(
    (segments["segment"] == "Power User").sum()
)

active_user_percentage = (
    active_users / total_users * 100
    if total_users
    else 0
)


# --------------------------------------------------
# PLOTLY THEME
# --------------------------------------------------

plotly_template = (
    "plotly_dark"
    if st.get_option("theme.base") == "dark"
    else "plotly_white"
)

segment_colors = {
    "Power User": "#55C9B5",
    "Regular User": "#3985E8",
    "Casual User": "#E8B45B",
    "Inactive User": "#84909D",
}


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

header_col1, header_col2 = st.columns(
    [4, 1],
    vertical_alignment="center",
)

with header_col1:

    st.title("User Behaviour")

    st.caption(
        "Understand how users engage, how activity is distributed "
        "and whether users return over time."
    )

with header_col2:

    st.caption("REPORTING DATE")

    st.markdown(
        f"**{as_of_date.strftime('%d %b %Y')}**"
    )

st.caption(
    "Engagement analysis uses distinct feature-usage days "
    "during the latest 30-day period."
)


# --------------------------------------------------
# ENGAGEMENT OVERVIEW
# --------------------------------------------------

st.subheader("Engagement overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total users",
        f"{total_users:,}",
        help="Total registered users in the active dataset.",
    )

with col2:
    st.metric(
        "Active users",
        f"{active_users:,}",
        help=(
            "Users with at least one feature-usage day "
            "during the latest 30 days."
        ),
    )

with col3:
    st.metric(
        "Inactive users",
        f"{inactive_users:,}",
        help=(
            "Users with no feature usage during "
            "the latest 30 days."
        ),
    )

with col4:
    st.metric(
        "Power users",
        f"{power_users:,}",
        help=(
            "Users with feature usage on at least "
            "10 distinct days during the latest 30 days."
        ),
    )

st.caption(
    f"{active_user_percentage:.1f}% of registered users "
    "were active during the reporting period."
)

st.divider()


# --------------------------------------------------
# USER SEGMENT ANALYSIS
# --------------------------------------------------

st.subheader("User segment analysis")

st.caption(
    "Explore the distribution of users based on their "
    "feature-usage frequency."
)

segment_chart_col, segment_detail_col = st.columns(
    [1.15, 1],
    gap="large",
)

if not segment_summary.empty:

    with segment_chart_col:

        with st.container(border=True):

            st.markdown("#### Segment distribution")

            ordered_segments = segment_summary.copy()

            fig_segment = px.bar(
                ordered_segments.sort_values(
                    "users",
                    ascending=True,
                ),
                x="users",
                y="segment",
                orientation="h",
                text="users",
                color="segment",
                color_discrete_map=segment_colors,
                template=plotly_template,
                labels={
                    "users": "Number of users",
                    "segment": "User segment",
                },
            )

            fig_segment.update_traces(
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "%{x:,} users"
                    "<extra></extra>"
                ),
            )

            fig_segment.update_layout(
                height=320,
                margin=dict(
                    l=10,
                    r=35,
                    t=15,
                    b=10,
                ),
                showlegend=False,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(
                    title=None,
                    showgrid=True,
                    gridcolor="rgba(128,128,128,0.14)",
                    zeroline=False,
                ),
                yaxis=dict(
                    title=None,
                    showgrid=False,
                ),
            )

            st.plotly_chart(
                fig_segment,
                width="stretch",
                config={
                    "displayModeBar": False,
                    "responsive": True,
                },
            )

    with segment_detail_col:

        with st.container(border=True):

            st.markdown("#### Segment composition")

            fig_share = px.pie(
                segment_summary,
                names="segment",
                values="users",
                hole=0.68,
                color="segment",
                color_discrete_map=segment_colors,
                template=plotly_template,
            )

            fig_share.update_traces(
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

            fig_share.update_layout(
                height=320,
                margin=dict(
                    l=10,
                    r=10,
                    t=15,
                    b=10,
                ),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.15,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=10),
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )

            st.plotly_chart(
                fig_share,
                width="stretch",
                config={
                    "displayModeBar": False,
                    "responsive": True,
                },
            )

    with st.container(border=True):

        st.markdown("#### Segment characteristics")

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
        )

        st.caption(
            "Power: at least 10 active days | "
            "Regular: 4–9 days | "
            "Casual: 1–3 days | "
            "Inactive: 0 days."
        )

else:

    st.info(
        "No user segment information is available "
        "for the active dataset."
    )


st.divider()


# --------------------------------------------------
# RETENTION COHORT ANALYSIS
# --------------------------------------------------

st.subheader("Monthly cohort retention")

st.caption(
    "Track the percentage of users who return after joining "
    "the product, grouped by their signup month."
)

if not retention_matrix.empty:

    with st.container(border=True):

        retention_display = retention_matrix.copy()

        retention_display.index = (
            retention_display.index.astype(str)
        )

        fig_retention = px.imshow(
            retention_display,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale=[
                "#172A3A",
                "#245A72",
                "#3985E8",
                "#55C9B5",
            ],
            template=plotly_template,
            labels={
                "x": "Months since signup",
                "y": "Signup cohort",
                "color": "Retention (%)",
            },
        )

        fig_retention.update_layout(
            height=max(
                400,
                min(650, len(retention_display) * 42),
            ),
            margin=dict(
                l=15,
                r=15,
                t=20,
                b=15,
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_colorbar=dict(
                title="Retention %",
            ),
        )

        st.plotly_chart(
            fig_retention,
            width="stretch",
            config={
                "displayModeBar": False,
                "responsive": True,
            },
        )

    st.caption(
        "Each cell represents the percentage of a signup cohort "
        "that performed at least one feature-usage event in that "
        "calendar month. A displayed 0.0% represents an observed "
        "period with no retained users. Blank cells represent "
        "future periods that have not yet been observed."
    )

else:

    st.info(
        "There is not enough data to display cohort retention."
    )


st.divider()


# --------------------------------------------------
# USER EXPLORER
# --------------------------------------------------

st.subheader("User explorer")

st.caption(
    "Search and inspect individual user engagement information."
)

with st.container(border=True):

    search_col, filter_col = st.columns(
        [1.5, 1],
        gap="medium",
    )

    with search_col:

        search_query = st.text_input(
            "Search by user ID",
            placeholder="Example: U00001",
        )

    with filter_col:

        segment_filter = st.selectbox(
            "Filter by user segment",
            options=[
                "All segments",
                "Power User",
                "Regular User",
                "Casual User",
                "Inactive User",
            ],
        )

    filtered_users = segments.copy()

    if segment_filter != "All segments":

        filtered_users = filtered_users[
            filtered_users["segment"] == segment_filter
        ]

    if search_query:

        filtered_users = filtered_users[
            filtered_users["user_id"].astype(str).str.contains(
                search_query,
                case=False,
                na=False,
            )
        ]

    display_columns = [
        "user_id",
        "signup_date",
        "country",
        "subscription_plan",
        "active_days",
        "sessions",
        "segment",
    ]

    available_columns = [
        column
        for column in display_columns
        if column in filtered_users.columns
    ]

    st.dataframe(
        filtered_users[available_columns].head(1000),
        hide_index=True,
        width="stretch",
    )

    if len(filtered_users) > 1000:

        st.caption(
            "Showing the first 1,000 matching users. "
            "Refine your search or segment filter to narrow "
            "the results."
        )

    st.caption(
        f"Showing {min(len(filtered_users), 1000):,} of "
        f"{len(filtered_users):,} matching users "
        f"({total_users:,} users in total)."
    )


# --------------------------------------------------
# METHODOLOGY
# --------------------------------------------------

st.divider()

with st.expander("Understanding user behaviour metrics"):

    st.markdown(
        """
        **Engagement overview**

        User activity is measured through distinct days on which
        users performed at least one feature-usage event.

        **User segmentation**

        - Power User: at least 10 distinct active days.
        - Regular User: 4–9 distinct active days.
        - Casual User: 1–3 distinct active days.
        - Inactive User: no feature usage during the period.

        **Cohort retention**

        Users are grouped by signup month. A user is considered
        retained in a calendar month when they perform at least
        one feature-usage event during that month.

        Month 0 represents the signup month. Future, unobserved
        months are left blank rather than treated as zero retention.

        These are rule-based analytical definitions, not
        machine-learning user classifications.
        """
    )
