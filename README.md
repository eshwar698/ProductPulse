# ProductPulse

**Product Analytics & Decision Intelligence Platform**

ProductPulse is a product analytics platform designed to transform user activity data into actionable product insights. It brings together engagement measurement, feature adoption analysis, user segmentation, cohort retention, and evidence-backed recommendations in one interactive workspace.

The platform combines deterministic analytics and rule-based intelligence with optional local AI-powered explanations, helping product teams understand how users interact with a product and identify areas that may require attention.


## Application Screenshots

### Product Overview
Monitor product health, engagement trends, active users and retention.

![ProductPulse Overview](assets/screenshots/overview.webp)

### User Behaviour
Explore user engagement, activity distributions and user segments.

![User Behaviour](assets/screenshots/user-behaviour.webp)

### Feature Performance
Compare feature adoption rates and usage volume.

![Feature Performance](assets/screenshots/feature-performance.webp)

### Product Insights
Review automatically detected product signals and their supporting evidence.

![Product Insights](assets/screenshots/insights.webp)

### Product Recommendations
Explore prioritised, evidence-linked actions for product improvement.

![Product Recommendations](assets/screenshots/recommendations.webp)

### Data Workspace
Upload, validate, inspect and search product datasets.

![Data Workspace](assets/screenshots/data-workspace.webp)

## Key Features

### Product Overview
- Monitor Daily Active Users (DAU), Weekly Active Users (WAU), and Monthly Active Users (MAU).
- Track engagement metrics, including sessions per active user and average session duration.
- Explore activity trends and product performance through interactive visualizations.

### User Behaviour Analysis
- Analyse user activity and engagement patterns.
- Segment users into Power, Regular, Casual, and Inactive categories.
- Explore user-level activity information and engagement distributions.

### Feature Performance
- Evaluate feature adoption across the registered user base.
- Compare feature usage, adoption rates, and engagement.
- Examine product engagement stages, from signup to repeat feature usage.

### Retention Analysis
- Group users into monthly signup cohorts.
- Measure monthly feature-usage retention.
- Distinguish observed periods with zero activity from future, unobserved periods.

### Insights & Recommendations
- Generate rule-based product insights from calculated analytics.
- Identify adoption patterns, inactive users, activity trends, and retention observations.
- Generate recommendations linked to the insights that support them.

### Local AI Explanations
- Generate natural-language explanations for insights and recommendations.
- Uses Ollama with the Qwen3 4B Instruct model.
- AI explanations are generated on demand.
- The AI layer interprets existing analytical results rather than replacing the underlying calculations.

### Data Workspace
- Load the built-in sample datasets.
- Upload compatible CSV datasets.
- Validate uploaded data before activating it.
- Inspect dataset summaries, data quality observations, and records.
- Search across dataset columns to locate matching records.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Application Framework | Streamlit |
| Data Processing | Pandas, NumPy |
| Data Visualisation | Plotly |
| Local AI Runtime | Ollama |
| Language Model | Qwen3 4B Instruct |
| Testing | Pytest |

## Application Architecture

ProductPulse follows a modular structure that separates data handling, analytics, intelligence, AI explanations, and presentation.

```text
ProductPulse/
│
├── app.py
├── requirements.txt
├── README.md
├── pytest.ini
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── sample/
│       ├── users.csv
│       ├── events.csv
│       └── features.csv
│
├── pages/
│   ├── 1_Overview.py
│   ├── 2_User_Behaviour.py
│   ├── 3_Feature_Performance.py
│   ├── 4_Insights.py
│   ├── 5_Recommendations.py
│   └── 6_Data_Workspace.py
│
├── src/
│   ├── ai/
│   │   ├── explainer.py
│   │   └── ollama_client.py
│   │
│   ├── analytics/
│   │   ├── metrics.py
│   │   ├── retention.py
│   │   ├── segmentation.py
│   │   └── funnel.py
│   │
│   ├── data/
│   │   ├── data_manager.py
│   │   ├── generate_data.py
│   │   ├── loader.py
│   │   └── validation.py
│   │
│   ├── intelligence/
│   │   ├── insights.py
│   │   └── recommendations.py
│   │
│   └── ui/
│       └── theme.py
│
└── tests/
    ├── test_ai.py
    ├── test_analytics.py
    ├── test_data.py
    └── test_intelligence.py
```

### Processing Workflow

1. **Data ingestion:** Load the built-in datasets or upload compatible CSV files.
2. **Data validation:** Check required columns, missing values, duplicate identifiers, invalid references, event types, timestamps, and other integrity conditions.
3. **Analytics processing:** Calculate engagement, feature adoption, user segments, retention, and engagement-stage populations.
4. **Insight generation:** Apply deterministic rules to identify noteworthy patterns.
5. **Recommendation generation:** Map insights to relevant product improvement actions.
6. **AI explanation:** Optionally use the local language model to explain existing insights and recommendations.
7. **Presentation:** Display results through the Streamlit application.

## Dataset Structure

ProductPulse uses three datasets: users, events, and features.

### 1. Users — `users.csv`

Contains registered user information.

| Column | Description |
|---|---|
| `user_id` | Unique user identifier |
| `signup_date` | User registration date |
| `country` | User's country |
| `subscription_plan` | Subscription category |
| `acquisition_channel` | User acquisition source |
| `device_type` | User device category |

### 2. Events — `events.csv`

Contains user activity and product interaction records.

| Column | Description |
|---|---|
| `event_id` | Unique event identifier |
| `user_id` | Associated user identifier |
| `session_id` | Session identifier |
| `event_timestamp` | Date and time of the event |
| `event_type` | Type of user activity |
| `feature_name` | Associated product feature |
| `device_type` | Device used |
| `session_duration_seconds` | Session duration in seconds |

Supported event types:

- `signup`
- `login`
- `page_view`
- `feature_used`
- `logout`

### 3. Features — `features.csv`

Contains information about product features.

| Column | Description |
|---|---|
| `feature_id` | Unique feature identifier |
| `feature_name` | Feature name |
| `category` | Feature category |
| `release_date` | Feature release date |

Uploaded datasets must contain the required columns and satisfy the application's data-integrity checks before activation.

## Analytics Methodology

### Active Users

A user is considered active when they perform at least one `feature_used` event.

- **DAU:** Unique feature-engaged users within the latest one-day window.
- **WAU:** Unique feature-engaged users within the latest seven-day window.
- **MAU:** Unique feature-engaged users within the latest 30-day window.

All windows include the dataset's reference date.

### Engagement Metrics

Engagement is measured over the latest 30 days.

- Active users: Unique users with feature-usage events.
- Engaged sessions: Unique sessions associated with feature usage.
- Sessions per active user: Engaged sessions divided by active users.
- Average session duration: Average of the maximum recorded duration per session within the analysis period.

### Feature Adoption

A user is counted as having adopted a feature when they generate at least one `feature_used` event on or after that feature's release date.

**Feature Adoption Rate:**

`Adopted Users / Eligible Registered Users × 100`

Eligible users are those who registered on or before the dataset's reference date.

Additional measures include total usage events, unique sessions, and average usage events per adopting user.

### User Segmentation

Users are classified according to their number of distinct feature-usage days during the latest 30-day period.

| Segment | Active Days |
|---|---:|
| Power User | 10 or more |
| Regular User | 4–9 |
| Casual User | 1–3 |
| Inactive User | 0 |

This is a rule-based segmentation approach, not an unsupervised machine-learning clustering model.

### Cohort Retention

Users are grouped by their calendar-month signup date.

A user is considered retained in a month if they perform at least one feature-usage event during that calendar month.

- Month 0 represents the signup month.
- Observed months with no activity are represented as 0% retention.
- Future, unobserved months are left blank rather than treated as zero.

### Engagement Stages

The platform evaluates four independent engagement populations:

1. Signup
2. Login
3. Feature Usage
4. Repeat Usage

Repeat usage means feature usage on at least two distinct calendar days.

Stage conversion is calculated relative to the total registered users. These stages are not treated as a strict sequential funnel.

## AI Integration

ProductPulse includes an optional AI explanation layer powered by Ollama.

**Model:** `qwen3:4b-instruct`

The model runs locally on the user's machine, avoiding the need for a paid external AI API.

The AI component:
- Explains existing analytical insights in natural language.
- Provides additional context for generated recommendations.
- Uses structured analytical information as its input.
- Runs only when an explanation is requested.

The AI layer does not independently calculate product metrics, alter analytical results, or establish causality from observed patterns.

The core analytics application remains usable without the local AI service.

## Installation and Setup

### Prerequisites

- Python 3.11 or later
- Git
- Ollama (optional, for AI explanations)

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ProductPulse
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Launch the Application

```powershell
streamlit run app.py
```

The application will be available at the local Streamlit address displayed in the terminal, typically `http://localhost:8501`.

## Optional: Enable Local AI Explanations

1. Install Ollama from [https://ollama.com](https://ollama.com).
2. Download the model:

```powershell
ollama pull qwen3:4b-instruct
```

3. Ensure Ollama is running.
4. Launch ProductPulse and request an explanation from the Insights or Recommendations pages.

No external API key is required for this local integration.

## Testing

ProductPulse includes automated tests for the main application components.

Run the complete test suite:

```powershell
pytest -v
```

Test coverage includes:

- AI client communication and error handling.
- Analytics calculations and retention logic.
- Dataset loading and validation.
- Insight generation and stable identifiers.
- Recommendation generation and insight linkage.

**Latest verified result: 45 tests passed.**

## Design Considerations and Limitations

- The included datasets are intended for demonstration and development.
- User segmentation, insights, and recommendations are rule-based.
- Feature adoption is measured against the total eligible registered user base; it is not adjusted for differences in feature age.
- Retention uses calendar-month cohorts rather than rolling-day retention.
- Engagement-stage populations are independently calculated and do not establish a sequential user journey.
- AI explanations depend on the local Ollama service and downloaded model. They are supplementary to deterministic analytics.
- ProductPulse is a local application in its current configuration; deploying it to a remote hosting environment would require separate consideration of AI runtime accessibility and data handling.

## Project Status

ProductPulse includes its core analytics pipeline, interactive dashboards, dataset workspace, rule-based intelligence, optional local AI explanations, and automated tests.

The project is intended as a product analytics and decision-support portfolio application.
