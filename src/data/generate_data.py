
"""
ProductPulse - Synthetic SaaS Data Generator

Generates reproducible demonstration data for:
- Users
- Product features
- User activity events

All generated records are synthetic.
"""

from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

RANDOM_SEED = 42
TOTAL_USERS = 2000

END_DATE = pd.Timestamp("2026-12-27")
START_DATE = END_DATE - pd.DateOffset(years=1)

OUTPUT_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "sample"
)

rng = np.random.default_rng(RANDOM_SEED)


# --------------------------------------------------
# PRODUCT FEATURES
# --------------------------------------------------

def generate_features():

    features = pd.DataFrame([
        {
            "feature_id": "F001",
            "feature_name": "Dashboard",
            "category": "Core",
            "release_date": "2025-06-01"
        },
        {
            "feature_id": "F002",
            "feature_name": "Reports",
            "category": "Analytics",
            "release_date": "2025-07-15"
        },
        {
            "feature_id": "F003",
            "feature_name": "Collaboration",
            "category": "Productivity",
            "release_date": "2025-09-01"
        },
        {
            "feature_id": "F004",
            "feature_name": "Integrations",
            "category": "Connectivity",
            "release_date": "2025-10-15"
        },
        {
            "feature_id": "F005",
            "feature_name": "Automation",
            "category": "Productivity",
            "release_date": "2026-01-15"
        }
    ])

    features["release_date"] = pd.to_datetime(
        features["release_date"]
    )

    return features


# --------------------------------------------------
# USER GENERATION
# --------------------------------------------------

def generate_users():

    user_ids = [
        f"U{i:05d}"
        for i in range(1, TOTAL_USERS + 1)
    ]

    signup_dates = (
        START_DATE
        + pd.to_timedelta(
            rng.integers(
                0,
                (END_DATE - START_DATE).days + 1,
                TOTAL_USERS
            ),
            unit="D"
        )
    )

    # Behaviour groups are internal generation
    # parameters, not displayed as observed facts.
    behaviour_groups = rng.choice(
        ["high", "medium", "low", "declining"],
        size=TOTAL_USERS,
        p=[0.20, 0.40, 0.25, 0.15]
    )

    users = pd.DataFrame({
        "user_id": user_ids,
        "signup_date": signup_dates,
        "country": rng.choice(
            ["United States", "United Kingdom", "India",
             "Canada", "Germany", "Australia", "Singapore"],
            TOTAL_USERS,
            p=[0.35, 0.12, 0.20, 0.08, 0.08, 0.10, 0.07]
        ),
        "subscription_plan": rng.choice(
            ["Free", "Pro", "Enterprise"],
            TOTAL_USERS,
            p=[0.65, 0.28, 0.07]
        ),
        "acquisition_channel": rng.choice(
            ["Organic", "Referral", "Paid", "Social"],
            TOTAL_USERS,
            p=[0.40, 0.25, 0.20, 0.15]
        ),
        "device_type": rng.choice(
            ["Desktop", "Mobile", "Tablet"],
            TOTAL_USERS,
            p=[0.60, 0.32, 0.08]
        ),
        "behaviour_group": behaviour_groups
    })

    return users


# --------------------------------------------------
# EVENT GENERATION
# --------------------------------------------------

def generate_events(users, features):

    feature_names = features["feature_name"].tolist()

    events = []
    event_counter = 1
    session_counter = 1

    for user in users.itertuples(index=False):

        signup_date = user.signup_date

        available_days = max(
            1,
            (END_DATE - signup_date).days + 1
        )

        # Different user groups have different
        # expected engagement levels.
        session_ranges = {
            "high": (35, 65),
            "medium": (15, 35),
            "low": (4, 15),
            "declining": (10, 35)
        }

        minimum, maximum = session_ranges[
            user.behaviour_group
        ]

        number_of_sessions = int(
            rng.integers(minimum, maximum + 1)
        )
        
        # Distribute sessions across days while allowing
        # multiple sessions on the same day.
        session_day_counts = np.zeros(
            available_days,
            dtype=int
        )

        for _ in range(number_of_sessions):

            # Prefer days with fewer sessions.
            day_weights = 1 / (1 + session_day_counts)

            day_weights = day_weights / day_weights.sum()

            selected_day = rng.choice(
                available_days,
                p=day_weights
            )

            # Limit each user to a maximum of 5 sessions per day.
            if session_day_counts[selected_day] < 5:
                session_day_counts[selected_day] += 1

        session_days = np.repeat(
            np.arange(available_days),
            session_day_counts
        )

        for day_offset in session_days:

            session_date = signup_date + pd.Timedelta(
                days=int(day_offset)
            )

            # Gradually reduce activity for the
            # declining engagement group.
            engagement_factor = 1.0

            if user.behaviour_group == "declining":
                progress = day_offset / available_days
                engagement_factor = max(
                    0.15,
                    1.0 - (progress * 0.85)
                )

                if rng.random() > engagement_factor:
                    continue

            session_id = f"S{session_counter:07d}"
            session_counter += 1

            session_duration = int(
                rng.integers(120, 1800)
            )

            number_of_events = int(
                rng.integers(2, 6)
            )
            latest_start_second = max(
                0,
                86400 - session_duration
            )

            session_start = (
                session_date
                + pd.Timedelta(
                    seconds=int(rng.integers(0, latest_start_second + 1))
                )
            )

            event_types = [
                "login",
                "page_view",
                "feature_used",
                "feature_used",
                "logout"
            ]

            for event_index in range(number_of_events):

                event_type = event_types[
                    min(event_index, len(event_types) - 1)
                ]

                feature_name = None

                if event_type == "feature_used":

                    # Only features released by the session date
                    # can be selected for usage.
                    available_features = features[
                        features["release_date"] <= session_date
                    ]

                    available_names = available_features[
                        "feature_name"
                    ].tolist()

                    # Preserve the original feature popularity weights.
                    feature_weights = {
                        "Dashboard": 0.35,
                        "Reports": 0.25,
                        "Collaboration": 0.15,
                        "Integrations": 0.15,
                        "Automation": 0.10
                    }

                    available_weights = np.array([
                        feature_weights[name]
                        for name in available_names
                    ])

                    # Normalize probabilities for the available features.
                    available_weights = (
                        available_weights / available_weights.sum()
                    )

                    feature_name = rng.choice(
                        available_names,
                        p=available_weights
                    )

                event_timestamp = (
                    session_start
                    + pd.Timedelta(
                        seconds=int(
                            event_index
                            * session_duration
                            / number_of_events
                        )
                    )
                )

                events.append({
                    "event_id": f"E{event_counter:08d}",
                    "user_id": user.user_id,
                    "session_id": session_id,
                    "event_timestamp": event_timestamp,
                    "event_type": event_type,
                    "feature_name": feature_name,
                    "device_type": user.device_type,
                    "session_duration_seconds": session_duration
                })

                event_counter += 1

        # A signup event ensures every registered
        # user has an explicit acquisition event.
        events.append({
            "event_id": f"E{event_counter:08d}",
            "user_id": user.user_id,
            "session_id": None,
            "event_timestamp": signup_date,
            "event_type": "signup",
            "feature_name": None,
            "device_type": user.device_type,
            "session_duration_seconds": 0
        })

        event_counter += 1

    events_df = pd.DataFrame(events)

    events_df = events_df.sort_values(
        "event_timestamp"
    ).reset_index(drop=True)

    return events_df


# --------------------------------------------------
# SAVE DATASETS
# --------------------------------------------------

def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Generating ProductPulse synthetic data...")

    features = generate_features()
    users = generate_users()
    events = generate_events(users, features)

    # Remove internal simulation parameter.
    users = users.drop(
        columns=["behaviour_group"]
    )

    users.to_csv(
        OUTPUT_DIR / "users.csv",
        index=False
    )

    events.to_csv(
        OUTPUT_DIR / "events.csv",
        index=False
    )

    features.to_csv(
        OUTPUT_DIR / "features.csv",
        index=False
    )

    print("\nDATA GENERATION COMPLETE")
    print("------------------------")
    print(f"Users:    {len(users):,}")
    print(f"Events:   {len(events):,}")
    print(f"Features: {len(features):,}")
    print(f"\nOutput directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
