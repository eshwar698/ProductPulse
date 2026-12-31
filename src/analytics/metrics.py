
import pandas as pd


def get_as_of_date(events):
    """Get the latest calendar date available in the dataset."""
    timestamps = pd.to_datetime(events["event_timestamp"])
    return timestamps.max().normalize()


def calculate_active_users(events, as_of_date=None):
    """
    Calculate DAU, WAU and MAU.

    Active user = user with at least one feature_used event.
    Windows include the as-of date.
    """
    events = events.copy()
    events["event_timestamp"] = pd.to_datetime(events["event_timestamp"])

    if as_of_date is None:
        as_of_date = get_as_of_date(events)

    as_of_date = pd.Timestamp(as_of_date).normalize()

    engaged = events[events["event_type"] == "feature_used"]

    def count_users(days):
        start_date = as_of_date - pd.Timedelta(days=days - 1)

        period = engaged[
            (engaged["event_timestamp"] >= start_date)
            & (engaged["event_timestamp"] < as_of_date + pd.Timedelta(days=1))
        ]

        return period["user_id"].nunique()

    return {
        "DAU": count_users(1),
        "WAU": count_users(7),
        "MAU": count_users(30),
    }


def calculate_daily_active_users(events, days=30, as_of_date=None):
    """Return daily feature-engaged users for the requested number of days."""
    events = events.copy()
    events["event_timestamp"] = pd.to_datetime(events["event_timestamp"])

    if as_of_date is None:
        as_of_date = get_as_of_date(events)

    as_of_date = pd.Timestamp(as_of_date).normalize()
    start_date = as_of_date - pd.Timedelta(days=days - 1)

    engaged = events[events["event_type"] == "feature_used"].copy()
    engaged["date"] = engaged["event_timestamp"].dt.normalize()

    daily = (
        engaged.groupby("date")["user_id"]
        .nunique()
        .rename("active_users")
    )

    date_range = pd.date_range(start=start_date, end=as_of_date, freq="D")

    return daily.reindex(date_range, fill_value=0).rename_axis("date").reset_index()


def calculate_engagement_metrics(events, as_of_date=None):
    """Calculate basic engagement metrics over the last 30 days."""
    events = events.copy()
    events["event_timestamp"] = pd.to_datetime(events["event_timestamp"])

    if as_of_date is None:
        as_of_date = get_as_of_date(events)

    as_of_date = pd.Timestamp(as_of_date).normalize()
    start_date = as_of_date - pd.Timedelta(days=29)

    period = events[
        (events["event_timestamp"] >= start_date)
        & (events["event_timestamp"] < as_of_date + pd.Timedelta(days=1))
    ].copy()

    engaged = period[period["event_type"] == "feature_used"]

    active_users = engaged["user_id"].nunique()
    engaged_sessions = engaged["session_id"].nunique()

    if active_users > 0:
        sessions_per_user = engaged_sessions / active_users
    else:
        sessions_per_user = 0

    # Count each session once to avoid duplicating its duration
    session_durations = (
        period.dropna(subset=["session_id"])
        .groupby("session_id")["session_duration_seconds"]
        .max()
    )

    average_session_duration = (
        float(session_durations.mean()) if not session_durations.empty else 0.0
    )

    return {
        "active_users_30d": active_users,
        "engaged_sessions_30d": engaged_sessions,
        "sessions_per_active_user": round(sessions_per_user, 2),
        "average_session_duration_seconds": round(average_session_duration, 2),
    }


def calculate_feature_adoption(users, events, features, as_of_date=None):
    """
    Calculate feature adoption consistently across ProductPulse.

    Adopted users must have at least one feature_used event
    on or after the feature's release date.

    Eligible users are those who signed up on or before
    the dataset's as-of date.
    """

    users = users.copy()
    events = events.copy()
    features = features.copy()

    users["signup_date"] = pd.to_datetime(
        users["signup_date"]
    )

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    features["release_date"] = pd.to_datetime(
        features["release_date"]
    )

    if as_of_date is None:
        as_of_date = get_as_of_date(events)

    as_of_date = pd.Timestamp(as_of_date).normalize()
    end_date = as_of_date + pd.Timedelta(days=1)

    eligible_users = users[
        users["signup_date"] < end_date
    ]

    total_eligible_users = eligible_users["user_id"].nunique()

    feature_events = events[
        (events["event_type"] == "feature_used")
        & (events["event_timestamp"] < end_date)
    ]

    records = []

    for _, feature in features.iterrows():

        feature_name = feature["feature_name"]
        release_date = feature["release_date"]

        usage = feature_events[
            (feature_events["feature_name"] == feature_name)
            & (feature_events["event_timestamp"] >= release_date)
        ]

        adopted_users = usage["user_id"].nunique()
        total_events = len(usage)
        total_sessions = usage["session_id"].nunique()

        adoption_rate = (
            adopted_users / total_eligible_users * 100
            if total_eligible_users else 0.0
        )

        records.append({
            "feature_name": feature_name,
            "category": feature["category"],
            "release_date": release_date,
            "eligible_users": total_eligible_users,
            "adopted_users": adopted_users,
            "usage_events": total_events,
            "sessions": total_sessions,
            "adoption_rate": round(adoption_rate, 2),
            "events_per_user": round(
                total_events / adopted_users, 2
            ) if adopted_users else 0.0
        })

    return pd.DataFrame(records)
