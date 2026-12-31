
import pandas as pd


def calculate_funnel(users, events):
    """
    Calculate independent product engagement stage populations.

    Stages:
    1. Signup
    2. Login
    3. Feature Usage
    4. Repeat Usage

    Each stage is calculated independently.
    Events are not required to follow a strict chronological sequence.

    Conversion represents the percentage of registered users
    represented at each stage, not sequential conversion.
    """

    events = events.copy()

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    signup_users = set(users["user_id"].unique())

    login_users = set(
        events.loc[
            events["event_type"] == "login",
            "user_id"
        ].unique()
    )

    feature_events = events[
        events["event_type"] == "feature_used"
    ].copy()

    feature_users = set(
        feature_events["user_id"].unique()
    )

    feature_events["activity_date"] = (
        feature_events["event_timestamp"].dt.normalize()
    )

    usage_days = feature_events.groupby("user_id")[
        "activity_date"
    ].nunique()

    repeat_users = set(
        usage_days[usage_days >= 2].index
    )

    stages = [
        ("Signup", signup_users),
        ("Login", login_users),
        ("Feature Usage", feature_users),
        ("Repeat Usage", repeat_users),
    ]

    total_signups = len(signup_users)

    results = []

    for stage_name, stage_users in stages:

        count = len(stage_users)

        conversion_from_signup = (
            count / total_signups * 100
            if total_signups else 0.0
        )

        results.append({
            "stage": stage_name,
            "users": count,
            "conversion_from_signup": round(
                conversion_from_signup, 2
            )
        })

    return pd.DataFrame(results)
