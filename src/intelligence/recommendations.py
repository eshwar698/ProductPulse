
def generate_recommendations(insights):
    """
    Convert detected product insights into practical,
    evidence-linked recommendations.

    Recommendations are rule-based. They suggest actions
    to investigate, not guaranteed outcomes.

    Rules are matched using stable insight identifiers
    rather than display titles.
    """

    recommendations = []

    recommendation_rules = {

        # --------------------------------------------------
        # FEATURE ADOPTION
        # --------------------------------------------------

        "lowest_feature_adoption": {
            "title": "Improve feature discovery and adoption",
            "action": (
                "Review how users discover the feature with the "
                "lowest adoption. Consider clearer feature entry "
                "points, in-product guidance and a short "
                "onboarding walkthrough."
            ),
            "reason": (
                "This feature has the lowest adoption among released "
                "features based on observed cumulative adoption."
            ),
            "priority": "High",
            "effort": "Medium",
            "impact": "Potentially High",
            "metric": "Feature adoption rate"
        },

        "highest_feature_adoption": {
            "title": "successful feature adoption patterns",
            "action": (
                "Examine which workflows within the most widely "
                "adopted feature are frequently used. Consider "
                "whether successful discovery and usability "
                "practices can inform improvements to other features."
            ),
            "reason": (
                "This feature has the highest observed cumulative "
                "adoption among the released features."
            ),
            "priority": "Low",
            "effort": "Low",
            "impact": "Potentially Medium",
            "metric": "Feature adoption rate"
        },

        # --------------------------------------------------
        # USER ENGAGEMENT
        # --------------------------------------------------

        "inactive_users": {
            "title": "Investigate inactive user behaviour",
            "action": (
                "Investigate the behaviour of inactive users. "
                "Compare their signup channel, subscription plan "
                "and earlier feature usage. Consider targeted "
                "re-engagement experiments."
            ),
            "reason": (
                "A meaningful share of registered users had "
                "no feature usage during the latest 30 days."
            ),
            "priority": "High",
            "effort": "Medium",
            "impact": "Potentially High",
            "metric": "30-day active user rate"
        },

        # --------------------------------------------------
        # USER SEGMENTS
        # --------------------------------------------------

        "power_user_presence": {
            "title": "Learn from highly engaged users",
            "action": (
                "Study the feature usage patterns of Power Users. "
                "Identify commonly used workflows and explore "
                "whether useful practices can be shared with "
                "less-engaged user groups."
            ),
            "reason": (
                "A distinct group of users demonstrates frequent "
                "feature engagement."
            ),
            "priority": "Medium",
            "effort": "Low",
            "impact": "Potentially Medium",
            "metric": "Power User share"
        },

        # --------------------------------------------------
        # ACTIVITY TRENDS
        # --------------------------------------------------

        "activity_increase": {
            "title": "Investigate drivers of increased activity",
            "action": (
                "Examine which user segments and features "
                "contributed to the recent increase in activity. "
                "Monitor whether the trend continues over "
                "the next few weeks."
            ),
            "reason": (
                "Recent average daily activity is higher than "
                "the preceding comparison period."
            ),
            "priority": "Low",
            "effort": "Low",
            "impact": "Potentially Medium",
            "metric": "Daily Active Users"
        },

        "activity_decline": {
            "title": "Investigate declining daily activity",
            "action": (
                "Examine which user segments and features "
                "contributed to the recent decline in activity. "
                "Compare recent usage patterns with historical "
                "behaviour and investigate potential causes "
                "before testing corrective interventions."
            ),
            "reason": (
                "Recent average daily activity is lower than "
                "the preceding comparison period."
            ),
            "priority": "High",
            "effort": "Medium",
            "impact": "Potentially High",
            "metric": "Daily Active Users"
        },

        # --------------------------------------------------
        # RETENTION
        # --------------------------------------------------

        "retention_overview": {
            "title": "Investigate cohort retention patterns",
            "action": (
                "Compare retention across signup cohorts and "
                "investigate differences in their early product "
                "usage. Identify onboarding experiences that "
                "could be tested for newer cohorts."
            ),
            "reason": (
                "Cohort retention provides a way to examine "
                "how consistently users return after signup."
            ),
            "priority": "Medium",
            "effort": "Medium",
            "impact": "Potentially High",
            "metric": "Month 1 retention"
        }
    }

    for insight in insights:

        insight_id = insight.get("id")

        rule = recommendation_rules.get(insight_id)

        if rule is None:
            continue

        recommendations.append({
            "title": f"Explore: {rule['title']}",
            "linked_insight": insight["title"],
            "linked_insight_id": insight_id,
            "category": insight["category"],
            "priority": rule["priority"],
            "effort": rule["effort"],
            "impact": rule["impact"],
            "action": rule["action"],
            "reason": rule["reason"],
            "metric": rule["metric"],
            "evidence": insight["evidence"]
        })

    return recommendations
