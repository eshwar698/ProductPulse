
import pandas as pd


def validate_datasets(users, events, features):
    """
    Validate user, event and feature DataFrames.

    Returns:
        errors: critical data integrity issues
        warnings: non-critical observations
    """

    errors = []
    warnings = []

    required_columns = {
        "users": [
            "user_id", "signup_date", "country",
            "subscription_plan", "acquisition_channel",
            "device_type"
        ],
        "events": [
            "event_id", "user_id", "session_id",
            "event_timestamp", "event_type",
            "feature_name", "device_type",
            "session_duration_seconds"
        ],
        "features": [
            "feature_id", "feature_name",
            "category", "release_date"
        ]
    }

    datasets = {
        "users": users,
        "events": events,
        "features": features
    }

    # 1. Check required columns
    for name, required in required_columns.items():
        missing = set(required) - set(datasets[name].columns)

        if missing:
            errors.append(
                f"{name}: Missing columns {sorted(missing)}"
            )

    if errors:
        return errors, warnings

    # 2. Check duplicate identifiers
    if users["user_id"].duplicated().any():
        errors.append("Duplicate user IDs found.")

    if events["event_id"].duplicated().any():
        errors.append("Duplicate event IDs found.")

    if features["feature_id"].duplicated().any():
        errors.append("Duplicate feature IDs found.")

    # Duplicate feature names can cause ambiguous references.
    if features["feature_name"].dropna().duplicated().any():
        errors.append("Duplicate feature names found.")

    # Stop further validation if identifiers or feature names
    # are duplicated because reference checks may be unreliable.
    if errors:
        return errors, warnings

    # 3. Check essential missing values
    essential_columns = {
        "users": ["user_id", "signup_date"],
        "events": [
            "event_id", "user_id",
            "event_timestamp", "event_type"
        ],
        "features": ["feature_id", "feature_name"]
    }

    for name, columns in essential_columns.items():
        for column in columns:
            if datasets[name][column].isna().any():
                errors.append(
                    f"{name}: Missing values in {column}."
                )

    # 4. Check date validity
    signup_dates = pd.to_datetime(
        users["signup_date"], errors="coerce", utc=True
    )

    event_dates = pd.to_datetime(
        events["event_timestamp"], errors="coerce", utc=True
    )

    release_dates = pd.to_datetime(
        features["release_date"], errors="coerce", utc=True
    )

    if signup_dates.isna().any():
        errors.append("Invalid signup dates found.")

    if event_dates.isna().any():
        errors.append("Invalid event timestamps found.")

    if release_dates.isna().any():
        errors.append("Some feature release dates are invalid.")

    # Stop temporal checks if dates cannot be reliably compared.
    # Invalid release dates are treated as errors because feature
    # availability cannot be established without them.
    
    # 5. Check user references
    valid_user_ids = set(users["user_id"].dropna())
    event_user_ids = set(events["user_id"].dropna())

    unknown_users = event_user_ids - valid_user_ids

    if unknown_users:
        errors.append(
            f"{len(unknown_users)} unknown user IDs in events."
        )

    # 6. Check feature references
    valid_features = set(features["feature_name"].dropna())
    used_features = set(events["feature_name"].dropna())

    unknown_features = used_features - valid_features

    if unknown_features:
        errors.append(
            f"Unknown feature names: {sorted(unknown_features)}"
        )

    # 7. Check event types
    allowed_event_types = {
        "signup", "login", "page_view",
        "feature_used", "logout"
    }

    invalid_types = (
        set(events["event_type"].dropna())
        - allowed_event_types
    )

    if invalid_types:
        errors.append(
            f"Invalid event types: {sorted(invalid_types)}"
        )

    # 8. Check events occurring before signup
    signup_lookup = users.assign(
        signup_date=signup_dates
    ).set_index("user_id")["signup_date"]

    event_signup_dates = events["user_id"].map(
        signup_lookup
    )

    if (
        event_dates < event_signup_dates
    ).fillna(False).any():
        errors.append("Events found before user signup.")

    # 9. Check feature usage events
    feature_events = events[
        events["event_type"] == "feature_used"
    ]

    invalid_feature_events = (
        feature_events["feature_name"].isna()
    )

    if invalid_feature_events.any():
        errors.append(
            "Feature usage events without feature names."
        )

    # 10. Check feature release-date integrity
    if not release_dates.isna().any():

        release_lookup = features.assign(
            release_date=release_dates
        ).set_index("feature_name")["release_date"]

        feature_event_dates = feature_events[
            "event_timestamp"
        ].pipe(
            pd.to_datetime, errors="coerce", utc=True
        )

        feature_release_dates = feature_events[
            "feature_name"
        ].map(release_lookup)

        before_release = (
            feature_event_dates < feature_release_dates
        ).fillna(False)

        if before_release.any():
            errors.append(
                f"{before_release.sum()} feature usage events "
                "occurred before their feature release dates."
            )

    # 11. Check session ownership
    session_events = events.dropna(
        subset=["session_id", "user_id"]
    )

    session_owner_counts = (
        session_events.groupby("session_id")["user_id"]
        .nunique()
    )

    if (session_owner_counts > 1).any():
        errors.append(
            "Some session IDs are associated with multiple users."
        )

    # 12. Check session durations
    durations = pd.to_numeric(
        events["session_duration_seconds"],
        errors="coerce"
    )

    if (durations.dropna() < 0).any():
        errors.append("Negative session durations found.")

    if durations.isna().any():
        warnings.append(
            "Some session durations are missing or invalid."
        )

    # 13. Non-critical quality observations
    if events["session_id"].isna().any():
        warnings.append("Some events have missing session IDs.")

    if not errors:
        warnings.append(
            "No critical data integrity issues detected."
        )

    return errors, warnings


if __name__ == "__main__":
    from src.data.loader import load_datasets

    print("Validating ProductPulse datasets...\n")

    users, events, features = load_datasets()

    errors, warnings = validate_datasets(
        users, events, features
    )

    for warning in warnings:
        print(f"INFO: {warning}")

    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        print("\nVALIDATION FAILED")
        raise SystemExit(1)

    print("\nVALIDATION PASSED")
