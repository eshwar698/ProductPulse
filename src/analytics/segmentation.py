
import pandas as pd


def calculate_user_segments(users, events, as_of_date=None):
    """
    Segment all users based on distinct days of feature usage
    during the latest 30 days available in the dataset.
    """

    users = users.copy()
    events = events.copy()

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    if as_of_date is None:
        as_of_date = events["event_timestamp"].max().normalize()

    as_of_date = pd.Timestamp(as_of_date).normalize()
    start_date = as_of_date - pd.Timedelta(days=29)

    # Filter feature usage within the 30-day period
    recent_events = events[
        (events["event_type"] == "feature_used")
        & (events["event_timestamp"] >= start_date)
        & (
            events["event_timestamp"]
            < as_of_date + pd.Timedelta(days=1)
        )
    ].copy()

    recent_events["activity_date"] = (
        recent_events["event_timestamp"].dt.normalize()
    )

    # Calculate activity statistics for each user
    activity = recent_events.groupby("user_id").agg(
        feature_usage_events=("event_id", "count"),
        active_days=("activity_date", "nunique"),
        sessions=("session_id", "nunique"),
        last_activity=("event_timestamp", "max")
    ).reset_index()

    # Include every user, even those with no recent activity
    segments = users.merge(
        activity,
        on="user_id",
        how="left"
    )

    numeric_columns = [
        "feature_usage_events",
        "active_days",
        "sessions"
    ]

    segments[numeric_columns] = (
        segments[numeric_columns].fillna(0).astype(int)
    )

    def assign_segment(active_days):
        if active_days >= 10:
            return "Power User"
        elif active_days >= 4:
            return "Regular User"
        elif active_days >= 1:
            return "Casual User"
        else:
            return "Inactive User"

    segments["segment"] = segments["active_days"].apply(
        assign_segment
    )

    return segments


def get_segment_summary(segments):
    """Summarise the number and percentage of users in each segment."""

    summary = (
        segments.groupby("segment")
        .agg(
            users=("user_id", "nunique"),
            average_active_days=("active_days", "mean"),
            average_sessions=("sessions", "mean")
        )
        .reset_index()
    )

    total_users = summary["users"].sum()

    summary["percentage"] = (
        summary["users"] / total_users * 100
        if total_users else 0
    )

    summary["percentage"] = summary["percentage"].round(2)
    summary["average_active_days"] = (
        summary["average_active_days"].round(2)
    )
    summary["average_sessions"] = (
        summary["average_sessions"].round(2)
    )

    return summary
