
import pandas as pd


def calculate_monthly_retention(users, events, as_of_date=None):
    """
    Calculate monthly cohort retention.

    Cohort:
        Calendar month in which a user signed up.

    Retained user:
        User with at least one feature_used event in a given
        calendar month.

    Month 0 represents the signup month.

    Observed months with no activity receive 0% retention.
    Future, unobserved months remain NaN.
    """

    users = users.copy()
    events = events.copy()

    if users.empty or events.empty:
        return pd.DataFrame()

    users["signup_date"] = pd.to_datetime(users["signup_date"])
    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    if as_of_date is None:
        as_of_date = events["event_timestamp"].max().normalize()

    as_of_date = pd.Timestamp(as_of_date).normalize()
    as_of_month = as_of_date.to_period("M")
    end_date = as_of_date + pd.Timedelta(days=1)

    # Exclude users who have not signed up by the as-of date.
    users = users[
        users["signup_date"].dt.normalize() <= as_of_date
    ].copy()

    if users.empty:
        return pd.DataFrame()

    # Assign each user to their signup month.
    users["cohort_month"] = (
        users["signup_date"].dt.to_period("M")
    )

    # Calculate original cohort sizes.
    cohort_sizes = (
        users.groupby("cohort_month")["user_id"]
        .nunique()
        .sort_index()
    )

    # Keep only meaningful feature-usage events within
    # the observed dataset period.
    feature_events = events[
        (events["event_type"] == "feature_used")
        & (events["event_timestamp"] < end_date)
    ].copy()

    feature_events["activity_month"] = (
        feature_events["event_timestamp"].dt.to_period("M")
    )

    # Attach signup cohorts to user activity.
    activity = feature_events.merge(
        users[["user_id", "cohort_month"]],
        on="user_id",
        how="inner"
    )

    # Calculate elapsed calendar months.
    activity["cohort_index"] = (
        (activity["activity_month"].dt.year
         - activity["cohort_month"].dt.year) * 12
        + (activity["activity_month"].dt.month
           - activity["cohort_month"].dt.month)
    )

    # Exclude activity before the user's signup cohort month.
    activity = activity[
        (activity["cohort_index"] >= 0)
        & (activity["activity_month"] <= as_of_month)
    ]

    # Count unique active users in each cohort and month.
    retention_counts = (
        activity.groupby(
            ["cohort_month", "cohort_index"]
        )["user_id"]
        .nunique()
    )

    # Create all cohort rows, including cohorts with no activity.
    max_cohort_index = max(
        (
            (as_of_month.year - cohort.year) * 12
            + as_of_month.month - cohort.month
        )
        for cohort in cohort_sizes.index
    )

    columns = list(range(max_cohort_index + 1))

    retention_matrix = pd.DataFrame(
        float("nan"),
        index=cohort_sizes.index,
        columns=columns
    )

    # Fill only observed months with zero initially.
    # Future months remain NaN.
    for cohort in cohort_sizes.index:

        observed_months = (
            (as_of_month.year - cohort.year) * 12
            + as_of_month.month - cohort.month
        )

        retention_matrix.loc[
            cohort, list(range(observed_months + 1))
        ] = 0.0

    # Insert actual retention percentages.
    for (cohort, cohort_index), active_users in retention_counts.items():

        cohort_size = cohort_sizes.loc[cohort]

        retention_matrix.loc[
            cohort, cohort_index
        ] = active_users / cohort_size * 100

    retention_matrix = retention_matrix.sort_index()
    retention_matrix.columns.name = "Months Since Signup"

    return retention_matrix.round(2)


def get_cohort_summary(retention_matrix):
    """Return a simple summary of cohort retention."""

    if retention_matrix.empty:
        return {
            "average_month_1_retention": 0.0,
            "average_month_3_retention": 0.0,
            "total_cohorts": 0
        }

    month_1 = (
        retention_matrix[1].dropna().mean()
        if 1 in retention_matrix.columns else 0.0
    )

    month_3 = (
        retention_matrix[3].dropna().mean()
        if 3 in retention_matrix.columns else 0.0
    )

    return {
        "average_month_1_retention": round(float(month_1), 2),
        "average_month_3_retention": round(float(month_3), 2),
        "total_cohorts": len(retention_matrix)
    }
