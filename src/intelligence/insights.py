
import pandas as pd

from src.analytics.metrics import (
    calculate_daily_active_users,
    calculate_feature_adoption
)

from src.analytics.retention import (
    calculate_monthly_retention,
    get_cohort_summary
)

from src.analytics.segmentation import (
    calculate_user_segments
)


def generate_insights(users, events, features):
    """
    Generate evidence-backed product insights using
    deterministic analytical rules.

    Each insight has a stable identifier for linking
    recommendations independently of its display title.
    """

    insights = []

    events = events.copy()
    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    if events.empty:
        return insights

    as_of_date = events["event_timestamp"].max().normalize()

    # --------------------------------------------------
    # 1. FEATURE ADOPTION INSIGHTS
    # --------------------------------------------------

    feature_adoption = calculate_feature_adoption(
        users,
        events,
        features,
        as_of_date=as_of_date
    )

    if not feature_adoption.empty:

        # Exclude features that have not yet been released.
        released_features = feature_adoption[
            feature_adoption["release_date"] <= as_of_date
        ].copy()

        if not released_features.empty:

            highest = released_features.loc[
                released_features["adoption_rate"].idxmax()
            ]

            lowest = released_features.loc[
                released_features["adoption_rate"].idxmin()
            ]

            total_eligible_users = int(
                highest["eligible_users"]
            )

            insights.append({
                "id": "highest_feature_adoption",
                "category": "Feature Adoption",
                "title": (
                    f"{highest['feature_name']} leads feature adoption"
                ),
                "description": (
                    f"{highest['adoption_rate']:.2f}% of eligible users "
                    f"have used {highest['feature_name']} at least once "
                    "since its release."
                ),
                "evidence": (
                    f"{int(highest['adopted_users']):,} of "
                    f"{total_eligible_users:,} eligible users."
                ),
                "severity": "Positive"
            })

            insights.append({
                "id": "lowest_feature_adoption",
                "category": "Feature Adoption",
                "title": (
                    f"{lowest['feature_name']} has the lowest adoption"
                ),
                "description": (
                    f"{lowest['feature_name']} has the lowest observed "
                    "cumulative adoption among the released features."
                ),
                "evidence": (
                    f"{int(lowest['adopted_users']):,} of "
                    f"{total_eligible_users:,} eligible users adopted it "
                    f"({lowest['adoption_rate']:.2f}%)."
                ),
                "severity": "Attention"
            })

    # --------------------------------------------------
    # 2. USER ENGAGEMENT INSIGHTS
    # --------------------------------------------------

    segments = calculate_user_segments(
        users,
        events,
        as_of_date
    )

    total_users = len(segments)

    inactive_users = int(
        (segments["segment"] == "Inactive User").sum()
    )

    inactive_rate = (
        inactive_users / total_users * 100
        if total_users else 0
    )

    if inactive_rate >= 10:

        insights.append({
            "id": "inactive_users",
            "category": "User Engagement",
            "title": "A notable share of users is inactive",
            "description": (
                f"{inactive_rate:.1f}% of registered users had "
                "no feature usage during the latest 30 days."
            ),
            "evidence": (
                f"{inactive_users:,} of {total_users:,} users "
                "were classified as inactive."
            ),
            "severity": "Attention"
        })

    # --------------------------------------------------
    # 3. POWER USER INSIGHTS
    # --------------------------------------------------

    power_users = int(
        (segments["segment"] == "Power User").sum()
    )

    power_rate = (
        power_users / total_users * 100
        if total_users else 0
    )

    if power_rate > 0:

        insights.append({
            "id": "power_user_presence",
            "category": "User Segments",
            "title": "A group of users demonstrates high engagement",
            "description": (
                f"{power_rate:.1f}% of users qualify as Power Users "
                "based on feature usage across at least 10 distinct days."
            ),
            "evidence": (
                f"{power_users:,} users met the Power User threshold."
            ),
            "severity": "Positive"
        })

    # --------------------------------------------------
    # 4. DAILY ACTIVITY TREND
    # --------------------------------------------------

    daily_activity = calculate_daily_active_users(
        events,
        days=30,
        as_of_date=as_of_date
    )

    # Verify actual historical coverage, not just the
    # length of the zero-filled daily activity dataframe.
    first_event_date = (
        events["event_timestamp"].min().normalize()
    )

    available_days = (
        (as_of_date - first_event_date).days + 1
    )

    if available_days >= 14:

        recent_average = daily_activity.tail(7)[
            "active_users"
        ].mean()

        previous_average = daily_activity.iloc[-14:-7][
            "active_users"
        ].mean()

        if previous_average > 0:

            change = (
                (recent_average - previous_average)
                / previous_average
                * 100
            )

            if change >= 5:

                insights.append({
                    "id": "activity_increase",
                    "category": "Activity Trend",
                    "title": "Daily activity has increased",
                    "description": (
                        "Average daily active users increased over "
                        "the latest seven days compared with the "
                        "preceding seven-day period."
                    ),
                    "evidence": (
                        f"Average DAU increased by {change:.1f}% "
                        f"({recent_average:.1f} vs "
                        f"{previous_average:.1f})."
                    ),
                    "severity": "Positive"
                })

            elif change <= -5:

                insights.append({
                    "id": "activity_decline",
                    "category": "Activity Trend",
                    "title": "Daily activity has declined",
                    "description": (
                        "Average daily active users decreased over "
                        "the latest seven days compared with the "
                        "preceding seven-day period."
                    ),
                    "evidence": (
                        f"Average DAU changed by {change:.1f}% "
                        f"({recent_average:.1f} vs "
                        f"{previous_average:.1f})."
                    ),
                    "severity": "Attention"
                })

    # --------------------------------------------------
    # 5. RETENTION INSIGHTS
    # --------------------------------------------------

    retention_matrix = calculate_monthly_retention(
        users,
        events,
        as_of_date=as_of_date
    )

    retention_summary = get_cohort_summary(
        retention_matrix
    )

    month_1_retention = retention_summary[
        "average_month_1_retention"
    ]

    # Count only cohorts with an observed Month 1 value.
    observed_month_1_cohorts = (
        int(retention_matrix[1].notna().sum())
        if (
            not retention_matrix.empty
            and 1 in retention_matrix.columns
        )
        else 0
    )

    if observed_month_1_cohorts > 1:

        insights.append({
            "id": "retention_overview",
            "category": "Retention",
            "title": "Monthly cohort retention overview",
            "description": (
                f"Average Month 1 retention across available "
                f"cohorts is {month_1_retention:.1f}%."
            ),
            "evidence": (
                f"Calculated across "
                f"{observed_month_1_cohorts} cohorts with "
                "observable Month 1 retention."
            ),
            "severity": "Informational"
        })

    return insights
