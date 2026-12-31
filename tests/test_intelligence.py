
import pandas as pd

from src.data.loader import load_datasets
from src.intelligence.insights import generate_insights
from src.intelligence.recommendations import generate_recommendations


# --------------------------------------------------
# 1. INSIGHT GENERATION
# --------------------------------------------------

def test_insights_are_generated():
    users, events, features = load_datasets()

    insights = generate_insights(users, events, features)

    assert isinstance(insights, list)
    assert len(insights) > 0

    for insight in insights:
        assert "id" in insight
        assert "category" in insight
        assert "title" in insight
        assert "description" in insight
        assert "evidence" in insight
        assert "severity" in insight

        assert insight["severity"] in [
            "Positive",
            "Attention",
            "Informational"
        ]


def test_insights_have_unique_stable_identifiers():
    users, events, features = load_datasets()

    insights = generate_insights(users, events, features)

    insight_ids = [insight["id"] for insight in insights]

    assert len(insight_ids) == len(set(insight_ids))

    expected_ids = {
        "highest_feature_adoption",
        "lowest_feature_adoption",
        "inactive_users",
        "power_user_presence",
        "activity_increase",
        "activity_decline",
        "retention_overview"
    }

    assert set(insight_ids).issubset(expected_ids)


# --------------------------------------------------
# 2. FEATURE ADOPTION INSIGHTS
# --------------------------------------------------

def test_unreleased_features_are_excluded_from_adoption_insights():
    users, events, features = load_datasets()

    future_feature = features.iloc[[0]].copy()

    future_feature["feature_id"] = "FUTURE_001"
    future_feature["feature_name"] = "Future Test Feature"
    future_feature["release_date"] = (
        pd.to_datetime(events["event_timestamp"]).max()
        + pd.Timedelta(days=30)
    )

    features_with_future = pd.concat(
        [features, future_feature],
        ignore_index=True
    )

    insights = generate_insights(
        users,
        events,
        features_with_future
    )

    adoption_insights = [
        insight for insight in insights
        if insight["id"] in {
            "highest_feature_adoption",
            "lowest_feature_adoption"
        }
    ]

    for insight in adoption_insights:
        assert "Future Test Feature" not in insight["title"]
        assert "Future Test Feature" not in insight["description"]


# --------------------------------------------------
# 3. ACTIVITY TREND INSIGHTS
# --------------------------------------------------

def test_activity_trend_not_generated_with_insufficient_history():
    users, events, features = load_datasets()

    events = events.copy()

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"]
    )

    latest_date = events["event_timestamp"].max().normalize()

    first_allowed_date = (
        latest_date - pd.Timedelta(days=9)
    )

    recent_events = events[
        events["event_timestamp"] >= first_allowed_date
    ].copy()

    insights = generate_insights(
        users,
        recent_events,
        features
    )

    activity_insights = [
        insight for insight in insights
        if insight["id"] in {
            "activity_increase",
            "activity_decline"
        }
    ]

    assert len(activity_insights) == 0


# --------------------------------------------------
# 4. RETENTION INSIGHTS
# --------------------------------------------------

def test_retention_insight_reports_observable_cohorts():
    users, events, features = load_datasets()

    insights = generate_insights(
        users,
        events,
        features
    )

    retention_insights = [
        insight for insight in insights
        if insight["id"] == "retention_overview"
    ]

    for insight in retention_insights:
        assert "observable Month 1 retention" in insight["evidence"]


# --------------------------------------------------
# 5. RECOMMENDATION GENERATION
# --------------------------------------------------

def test_recommendations_are_generated():
    users, events, features = load_datasets()

    insights = generate_insights(users, events, features)

    recommendations = generate_recommendations(insights)

    assert isinstance(recommendations, list)
    assert len(recommendations) > 0

    for recommendation in recommendations:
        assert "title" in recommendation
        assert "linked_insight" in recommendation
        assert "linked_insight_id" in recommendation
        assert "category" in recommendation
        assert "priority" in recommendation
        assert "effort" in recommendation
        assert "impact" in recommendation
        assert "action" in recommendation
        assert "reason" in recommendation
        assert "metric" in recommendation
        assert "evidence" in recommendation

        assert recommendation["priority"] in [
            "High",
            "Medium",
            "Low"
        ]

        assert recommendation["effort"] in [
            "Low",
            "Medium",
            "High"
        ]


# --------------------------------------------------
# 6. DYNAMIC FEATURE NAME SUPPORT
# --------------------------------------------------

def test_recommendations_support_dynamic_feature_names():

    insight = {
        "id": "lowest_feature_adoption",
        "category": "Feature Adoption",
        "title": "Analytics Hub has the lowest adoption",
        "description": "Analytics Hub has the lowest observed adoption.",
        "evidence": "200 of 1000 eligible users adopted it (20.00%).",
        "severity": "Attention"
    }

    recommendations = generate_recommendations([insight])

    assert len(recommendations) == 1

    recommendation = recommendations[0]

    assert recommendation["linked_insight"] == insight["title"]
    assert recommendation["linked_insight_id"] == insight["id"]
    assert "lowest adoption" in recommendation["reason"]


# --------------------------------------------------
# 7. DECLINING ACTIVITY RECOMMENDATION
# --------------------------------------------------

def test_declining_activity_generates_recommendation():

    insight = {
        "id": "activity_decline",
        "category": "Activity Trend",
        "title": "Daily activity has declined",
        "description": "Average daily activity has decreased.",
        "evidence": "Average DAU changed by -12.5%.",
        "severity": "Attention"
    }

    recommendations = generate_recommendations([insight])

    assert len(recommendations) == 1

    recommendation = recommendations[0]

    assert recommendation["priority"] == "High"
    assert recommendation["metric"] == "Daily Active Users"
    assert recommendation["linked_insight_id"] == "activity_decline"


# --------------------------------------------------
# 8. UNKNOWN INSIGHT HANDLING
# --------------------------------------------------

def test_unknown_insight_ids_are_ignored():

    insight = {
        "id": "unknown_test_insight",
        "category": "Test",
        "title": "Unknown insight",
        "description": "This insight has no recommendation rule.",
        "evidence": "Test evidence",
        "severity": "Informational"
    }

    recommendations = generate_recommendations([insight])

    assert recommendations == []


# --------------------------------------------------
# 9. EVIDENCE LINKING
# --------------------------------------------------

def test_recommendation_preserves_linked_insight_evidence():

    insight = {
        "id": "inactive_users",
        "category": "User Engagement",
        "title": "A notable share of users is inactive",
        "description": "Inactive users were detected.",
        "evidence": "250 of 1000 users were inactive.",
        "severity": "Attention"
    }

    recommendations = generate_recommendations([insight])

    assert len(recommendations) == 1

    recommendation = recommendations[0]

    assert recommendation["evidence"] == insight["evidence"]
    assert recommendation["linked_insight"] == insight["title"]
    assert recommendation["linked_insight_id"] == insight["id"]


# --------------------------------------------------
# 10. MULTIPLE RECOMMENDATIONS
# --------------------------------------------------

def test_multiple_insights_generate_multiple_recommendations():

    insights = [
        {
            "id": "inactive_users",
            "category": "User Engagement",
            "title": "A notable share of users is inactive",
            "description": "Inactive users detected.",
            "evidence": "250 users inactive.",
            "severity": "Attention"
        },
        {
            "id": "activity_decline",
            "category": "Activity Trend",
            "title": "Daily activity has declined",
            "description": "Activity decreased.",
            "evidence": "DAU decreased by 12%.",
            "severity": "Attention"
        }
    ]

    recommendations = generate_recommendations(insights)

    assert len(recommendations) == 2

    recommendation_ids = {
        recommendation["linked_insight_id"]
        for recommendation in recommendations
    }

    assert recommendation_ids == {
        "inactive_users",
        "activity_decline"
    }
