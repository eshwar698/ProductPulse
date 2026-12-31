
import pandas as pd

from src.data.loader import load_datasets, get_dataset_summary
from src.data.validation import validate_datasets


def make_valid_data():
    users = pd.DataFrame({
        "user_id": [1, 2],
        "signup_date": pd.to_datetime([
            "2026-01-01",
            "2026-01-02",
        ]),
        "country": ["India", "USA"],
        "subscription_plan": ["Free", "Pro"],
        "acquisition_channel": ["Organic", "Referral"],
        "device_type": ["Desktop", "Mobile"],
    })

    events = pd.DataFrame({
        "event_id": [1, 2, 3],
        "user_id": [1, 1, 2],
        "session_id": ["s1", "s1", "s2"],
        "event_timestamp": pd.to_datetime([
            "2026-01-01 10:00:00",
            "2026-01-01 10:05:00",
            "2026-01-02 11:00:00",
        ]),
        "event_type": [
            "feature_used",
            "login",
            "signup",
        ],
        "feature_name": [
            "Dashboard",
            None,
            None,
        ],
        "device_type": ["Desktop", "Desktop", "Mobile"],
        "session_duration_seconds": [300, 300, 200],
    })

    features = pd.DataFrame({
        "feature_id": [1],
        "feature_name": ["Dashboard"],
        "category": ["Core"],
        "release_date": pd.to_datetime(["2025-01-01"]),
    })

    return users, events, features


# --------------------------------------------------
# Existing data loading and validation tests
# --------------------------------------------------

def test_sample_datasets_load_successfully():
    users, events, features = load_datasets()

    assert not users.empty
    assert not events.empty
    assert not features.empty

    assert "user_id" in users.columns
    assert "event_id" in events.columns
    assert "feature_name" in features.columns


def test_dataset_summary():
    users, events, features = make_valid_data()

    summary = get_dataset_summary(users, events, features)

    assert summary["total_users"] == 2
    assert summary["total_events"] == 3
    assert summary["total_features"] == 1
    assert summary["total_sessions"] == 2


def test_valid_datasets_pass_validation():
    users, events, features = make_valid_data()

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert errors == []


def test_missing_required_column_is_detected():
    users, events, features = make_valid_data()

    users = users.drop(columns=["country"])

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert any("Missing columns" in error for error in errors)


def test_duplicate_user_ids_are_detected():
    users, events, features = make_valid_data()

    users.loc[1, "user_id"] = 1

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert "Duplicate user IDs found." in errors


def test_unknown_user_references_are_detected():
    users, events, features = make_valid_data()

    events.loc[0, "user_id"] = 999

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert any("unknown user IDs" in error for error in errors)


def test_invalid_event_types_are_detected():
    users, events, features = make_valid_data()

    events.loc[0, "event_type"] = "unknown_event"

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert any("Invalid event types" in error for error in errors)


def test_negative_session_duration_is_detected():
    users, events, features = make_valid_data()

    events.loc[0, "session_duration_seconds"] = -100

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert "Negative session durations found." in errors


def test_events_before_signup_are_detected():
    users, events, features = make_valid_data()

    events.loc[0, "event_timestamp"] = pd.Timestamp(
        "2025-12-31"
    )

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert "Events found before user signup." in errors


# --------------------------------------------------
# Additional validation tests
# --------------------------------------------------

def test_feature_usage_before_release_is_detected():
    users, events, features = make_valid_data()

    features.loc[0, "release_date"] = pd.Timestamp(
        "2026-01-01 12:00:00"
    )

    events.loc[0, "event_timestamp"] = pd.Timestamp(
        "2026-01-01 10:00:00"
    )

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert any(
        "feature usage events occurred before" in error
        for error in errors
    )


def test_duplicate_feature_names_are_detected():
    users, events, features = make_valid_data()

    features = pd.concat([
        features,
        pd.DataFrame({
            "feature_id": [2],
            "feature_name": ["Dashboard"],
            "category": ["Analytics"],
            "release_date": pd.to_datetime(["2026-01-01"]),
        })
    ], ignore_index=True)

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert "Duplicate feature names found." in errors


def test_session_ids_assigned_to_multiple_users_are_detected():
    users, events, features = make_valid_data()

    events.loc[2, "session_id"] = "s1"

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert (
        "Some session IDs are associated with multiple users."
        in errors
    )


def test_invalid_feature_release_dates_are_detected():
    users, events, features = make_valid_data()

    # Allow an invalid string in the datetime column.
    features["release_date"] = features[
        "release_date"
    ].astype(object)

    features.loc[0, "release_date"] = "invalid_date"

    errors, warnings = validate_datasets(
        users, events, features
    )

    assert "Some feature release dates are invalid." in errors
