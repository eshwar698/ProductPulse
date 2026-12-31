
import pandas as pd

from src.analytics.metrics import (
    get_as_of_date,
    calculate_active_users,
    calculate_daily_active_users,
    calculate_engagement_metrics,
    calculate_feature_adoption
)

from src.analytics.retention import (
    calculate_monthly_retention,
    get_cohort_summary,
)

from src.analytics.segmentation import (
    calculate_user_segments,
    get_segment_summary,
)

from src.analytics.funnel import calculate_funnel


def make_test_data():

    users = pd.DataFrame({
        "user_id": [1, 2, 3],
        "signup_date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01",
            "2026-01-01",
        ]),
    })

    events = pd.DataFrame({
        "event_id": [1, 2, 3, 4, 5, 6],
        "user_id": [1, 1, 2, 2, 2, 3],
        "session_id": ["s1", "s1", "s2", "s3", "s3", None],
        "event_timestamp": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 10:05:00",
            "2026-01-01 11:00:00",
            "2026-01-02 11:00:00",
            "2026-01-02 11:05:00",
            "2026-01-02 12:00:00",
        ]),
        "event_type": [
            "feature_used",
            "feature_used",
            "feature_used",
            "feature_used",
            "login",
            "signup",
        ],
        "feature_name": [
            "Dashboard",
            "Dashboard",
            "Reports",
            "Reports",
            None,
            None,
        ],
        "device_type": ["Desktop"] * 6,
        "session_duration_seconds": [
            300, 600, 400, 500, 500, None
        ],
    })

    features = pd.DataFrame({
        "feature_id": [1, 2],
        "feature_name": ["Dashboard", "Reports"],
        "category": ["Core", "Analytics"],
        "release_date": pd.to_datetime([
            "2025-01-01",
            "2025-01-01",
        ]),
    })

    return users, events, features


# --------------------------------------------------
# METRICS TESTS
# --------------------------------------------------

def test_as_of_date():

    users, events, features = make_test_data()

    result = get_as_of_date(events)

    assert result == pd.Timestamp("2026-01-02")


def test_active_users():

    users, events, features = make_test_data()

    result = calculate_active_users(
        events,
        as_of_date="2026-01-02"
    )

    assert result == {
        "DAU": 1,
        "WAU": 2,
        "MAU": 2,
    }


def test_daily_active_users():

    users, events, features = make_test_data()

    result = calculate_daily_active_users(
        events,
        days=2,
        as_of_date="2026-01-02"
    )

    assert len(result) == 2
    assert result["active_users"].tolist() == [2, 1]


def test_engagement_metrics():

    users, events, features = make_test_data()

    result = calculate_engagement_metrics(
        events,
        as_of_date="2026-01-02"
    )

    assert result["active_users_30d"] == 2
    assert result["engaged_sessions_30d"] == 3
    assert result["sessions_per_active_user"] == 1.5
    assert result["average_session_duration_seconds"] == 500.0


# --------------------------------------------------
# RETENTION TESTS
# --------------------------------------------------

def test_monthly_retention():

    users, events, features = make_test_data()

    result = calculate_monthly_retention(
        users,
        events
    )

    assert not result.empty

    assert (
        result.loc[
            pd.Period("2026-01", freq="M"),
            0
        ] == 66.67
    )


def test_cohort_summary():

    retention_matrix = pd.DataFrame(
        {
            0: [100.0, 100.0],
            1: [80.0, 60.0],
            3: [50.0, 40.0],
        },
        index=pd.PeriodIndex(
            ["2026-01", "2026-02"],
            freq="M"
        )
    )

    result = get_cohort_summary(retention_matrix)

    assert result["average_month_1_retention"] == 70.0
    assert result["average_month_3_retention"] == 45.0
    assert result["total_cohorts"] == 2


def test_retention_fills_observed_months_with_zero():

    users = pd.DataFrame({
        "user_id": [1, 2],
        "signup_date": pd.to_datetime([
            "2026-01-01",
            "2026-01-01"
        ])
    })

    events = pd.DataFrame({
        "user_id": [1, 1],
        "event_type": ["feature_used", "login"],
        "event_timestamp": pd.to_datetime([
            "2026-01-05",
            "2026-02-15"
        ])
    })

    result = calculate_monthly_retention(
        users,
        events,
        as_of_date="2026-02-15"
    )

    january = pd.Period("2026-01", freq="M")

    assert result.loc[january, 0] == 50.0
    assert result.loc[january, 1] == 0.0


def test_retention_includes_cohort_with_no_feature_usage():

    users = pd.DataFrame({
        "user_id": [1, 2, 3],
        "signup_date": pd.to_datetime([
            "2026-01-01",
            "2026-02-01",
            "2026-02-05"
        ])
    })

    events = pd.DataFrame({
        "user_id": [1, 1],
        "event_type": ["feature_used", "login"],
        "event_timestamp": pd.to_datetime([
            "2026-01-05",
            "2026-03-10"
        ])
    })

    result = calculate_monthly_retention(
        users,
        events,
        as_of_date="2026-03-10"
    )

    february = pd.Period("2026-02", freq="M")

    assert february in result.index
    assert result.loc[february, 0] == 0.0
    assert result.loc[february, 1] == 0.0


def test_retention_leaves_unobserved_months_as_nan():

    users = pd.DataFrame({
        "user_id": [1, 2],
        "signup_date": pd.to_datetime([
            "2026-01-01",
            "2026-02-01"
        ])
    })

    events = pd.DataFrame({
        "user_id": [1, 1],
        "event_type": ["feature_used", "login"],
        "event_timestamp": pd.to_datetime([
            "2026-01-05",
            "2026-02-15"
        ])
    })

    result = calculate_monthly_retention(
        users,
        events,
        as_of_date="2026-02-15"
    )

    february = pd.Period("2026-02", freq="M")

    assert result.loc[february, 0] == 0.0
    assert pd.isna(result.loc[february, 1])


# --------------------------------------------------
# SEGMENTATION TESTS
# --------------------------------------------------

def test_user_segmentation():

    users, events, features = make_test_data()

    result = calculate_user_segments(
        users,
        events,
        as_of_date="2026-01-02"
    )

    assert len(result) == 3

    assert (
        result.loc[
            result["user_id"] == 1,
            "segment"
        ].iloc[0] == "Casual User"
    )

    assert (
        result.loc[
            result["user_id"] == 2,
            "segment"
        ].iloc[0] == "Casual User"
    )

    assert (
        result.loc[
            result["user_id"] == 3,
            "segment"
        ].iloc[0] == "Inactive User"
    )


def test_segment_summary():

    users, events, features = make_test_data()

    segments = calculate_user_segments(
        users,
        events,
        as_of_date="2026-01-02"
    )

    result = get_segment_summary(segments)

    assert result["users"].sum() == 3
    assert round(result["percentage"].sum(), 2) == 100.0


# --------------------------------------------------
# FUNNEL TESTS
# --------------------------------------------------

def test_funnel():

    users, events, features = make_test_data()

    result = calculate_funnel(
        users,
        events
    )

    assert result["stage"].tolist() == [
        "Signup",
        "Login",
        "Feature Usage",
        "Repeat Usage",
    ]

    assert result["users"].tolist() == [3, 1, 2, 1]

    assert result["conversion_from_signup"].tolist() == [
        100.0,
        33.33,
        66.67,
        33.33
    ]

    # Independent stages can have different population sizes.
    # They are not required to decrease sequentially.
    feature_users = result.loc[
        result["stage"] == "Feature Usage",
        "users"
    ].iloc[0]

    login_users = result.loc[
        result["stage"] == "Login",
        "users"
    ].iloc[0]

    assert feature_users > login_users


# --------------------------------------------------
# FEATURE ADOPTION TESTS
# --------------------------------------------------

def test_feature_adoption():

    users, events, features = make_test_data()

    # Dashboard was available from January 1.
    # Reports was released on January 2.

    features.loc[
        features["feature_name"] == "Dashboard",
        "release_date"
    ] = pd.Timestamp("2026-01-01")

    features.loc[
        features["feature_name"] == "Reports",
        "release_date"
    ] = pd.Timestamp("2026-01-02")

    result = calculate_feature_adoption(
        users,
        events,
        features,
        as_of_date="2026-01-02"
    )

    dashboard = result[
        result["feature_name"] == "Dashboard"
    ].iloc[0]

    reports = result[
        result["feature_name"] == "Reports"
    ].iloc[0]

    # All three registered users are eligible.
    assert dashboard["eligible_users"] == 3
    assert reports["eligible_users"] == 3

    # Two Dashboard events belong to one unique user.
    assert dashboard["adopted_users"] == 1
    assert dashboard["usage_events"] == 2

    # The January 1 Reports event is excluded.
    assert reports["adopted_users"] == 1
    assert reports["usage_events"] == 1

    assert dashboard["adoption_rate"] == 33.33
    assert reports["adoption_rate"] == 33.33
