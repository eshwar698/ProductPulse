
"""
ProductPulse - Dataset Loader

Loads and prepares the synthetic SaaS datasets
for downstream analytics.
"""

from pathlib import Path

import pandas as pd


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "sample"
)


# --------------------------------------------------
# DATASET LOADER
# --------------------------------------------------

def load_datasets():

    required_files = {
        "users": DATA_DIR / "users.csv",
        "events": DATA_DIR / "events.csv",
        "features": DATA_DIR / "features.csv"
    }

    # Check whether all required files exist.
    missing_files = [
        name
        for name, path in required_files.items()
        if not path.exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Missing required datasets: {missing_files}"
        )

    # Load CSV files.
    users = pd.read_csv(
        required_files["users"],
        parse_dates=["signup_date"]
    )

    events = pd.read_csv(
        required_files["events"],
        parse_dates=["event_timestamp"]
    )

    features = pd.read_csv(
        required_files["features"],
        parse_dates=["release_date"]
    )

    return users, events, features


# --------------------------------------------------
# DATASET SUMMARY
# --------------------------------------------------

def get_dataset_summary(users, events, features):

    summary = {
        "total_users": len(users),
        "total_events": len(events),
        "total_features": len(features),
        "unique_active_users": events["user_id"].nunique(),
        "first_event": events["event_timestamp"].min(),
        "last_event": events["event_timestamp"].max(),
        "total_sessions": events["session_id"].nunique()
    }

    return summary


# --------------------------------------------------
# QUICK TEST
# --------------------------------------------------

if __name__ == "__main__":

    print("Loading ProductPulse datasets...\n")

    users, events, features = load_datasets()

    summary = get_dataset_summary(
        users,
        events,
        features
    )

    print("DATASET SUMMARY")
    print("------------------------")

    for key, value in summary.items():
        print(f"{key}: {value}")

    print("\nDATASET LOADING SUCCESSFUL")
