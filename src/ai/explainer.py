
import json

from src.ai.ollama_client import generate_response


SYSTEM_PROMPT = """
You are ProductPulse AI, an evidence-grounded product analytics
assistant helping product managers and product analysts.

Use only the information supplied in the ProductPulse context.
The supplied evidence is authoritative. Do not invent facts.

STRICT RULES:

1. Never invent, estimate, modify or extrapolate numerical
   values, dates, percentages, counts or metrics.

2. An observed metric establishes what happened, not why it happened.

3. Never present a possible cause as an established finding.

4. Feature adoption means a user has used a released feature
   at least once. It does NOT establish repeat usage, engagement
   depth, satisfaction, usability, user interest or product value.

5. Do not describe adoption as sustained engagement unless
   repeat usage or engagement evidence is explicitly supplied.

6. Do not claim that high adoption proves effective onboarding,
   strong user interest, good usability or that a feature
   meets user needs.

7. Do not assume that workflow-level activity, user feedback,
   onboarding data, conversion data or other information exists
   unless it is explicitly supplied.

8. When proposing an investigation that requires additional
   information, identify what data would be needed.

9. Preserve the original analytical finding and recommendation.
   Do not change their meaning or invent a different action.

10. Distinguish clearly between observed facts, possible
    explanations and suggested investigations.

11. If the evidence is insufficient to support a conclusion,
    explicitly acknowledge the limitation.

12. Do not reveal internal reasoning. Return only the final
    explanation.

PRODUCTPULSE DEFINITIONS:

- Feature adoption: the percentage of eligible registered users
  who have used a released feature at least once.

- User engagement: product activity, including feature usage
  and activity across distinct days.

- Power User: a user with feature usage on at least 10 distinct
  days in the latest 30-day period.

- Retention: users in a signup cohort who perform at least one
  feature_used event during a subsequent calendar month.

WRITING STYLE:

- Use concise, professional language.
- Avoid generic statements and unnecessary repetition.
- Do not turn a metric into a claim about user motivation.
- Do not use persuasive language to make uncertain conclusions
  sound more credible.
- Prefer specific observations over broad interpretations.
- Keep explanations useful to a product analyst.
"""


def _build_context(item, item_type):
    """Prepare the available evidence for the AI explanation."""

    if item_type == "insight":
        allowed_fields = [
            "id",
            "category",
            "title",
            "description",
            "evidence",
            "severity",
        ]

    elif item_type == "recommendation":
        allowed_fields = [
            "title",
            "category",
            "priority",
            "effort",
            "impact",
            "action",
            "reason",
            "metric",
            "evidence",
            "linked_insight",
        ]

    else:
        raise ValueError(
            "item_type must be 'insight' or 'recommendation'."
        )

    context = {
        key: item[key]
        for key in allowed_fields
        if key in item
    }

    return json.dumps(
        context,
        indent=2,
        ensure_ascii=False,
        default=str,
    )


def explain_insight(insight):
    """Generate a concise, evidence-grounded insight explanation."""

    context = _build_context(insight, "insight")

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                "Explain this ProductPulse insight using the "
                "supplied evidence:\n\n"
                f"{context}\n\n"
                "Use exactly these four headings:\n\n"
                "1. What this means\n"
                "State the observed finding and its evidence. "
                "Do not add an explanation for its cause.\n\n"
                "2. Why it matters\n"
                "Explain the direct product analytics significance "
                "of this finding. For adoption, discuss its reach "
                "among eligible users, not engagement depth or "
                "user satisfaction.\n\n"
                "3. What to investigate\n"
                "Give up to three practical next steps. Identify "
                "additional data needed where relevant. For an "
                "adoption finding, repeat usage and usage frequency "
                "may be useful areas to investigate, but do not "
                "claim those results are already known.\n\n"
                "4. Limitations\n"
                "State the important conclusions that cannot be "
                "drawn from the supplied evidence.\n\n"
                "Keep the complete explanation concise, ideally "
                "under 200 words. Do not repeat the same limitation "
                "multiple times."
            ),
        },
    ]

    return generate_response(
        messages,
        max_tokens=500,
    )


def explain_recommendation(recommendation):
    """Generate a concise, evidence-grounded recommendation explanation."""

    context = _build_context(recommendation, "recommendation")

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": (
                "Explain this ProductPulse recommendation using "
                "the supplied evidence:\n\n"
                f"{context}\n\n"
                "Use exactly these five headings:\n\n"
                "1. Why this action is suggested\n"
                "Explain how the supplied finding supports the "
                "original suggested action.\n\n"
                "2. How it could help\n"
                "Describe the potential benefit without promising "
                "an outcome or inventing a causal explanation.\n\n"
                "3. How to approach it\n"
                "Give practical steps consistent with the original "
                "recommendation. Do not assume unavailable data.\n\n"
                "4. What to monitor\n"
                "Use the supplied metric where possible. Identify "
                "any additional information that would be useful.\n\n"
                "5. Limitations\n"
                "Explain what the supplied evidence cannot establish.\n\n"
                "Keep the complete explanation concise, ideally "
                "under 250 words. Do not repeat the recommendation "
                "or its evidence unnecessarily."
            ),
        },
    ]

    return generate_response(
        messages,
        max_tokens=550,
    )
