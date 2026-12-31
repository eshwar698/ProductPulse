
import streamlit as st
import pandas as pd

from src.data.loader import load_datasets
from src.data.validation import validate_datasets

from src.data.data_manager import (
    DATASET_KEY,
    get_active_datasets,
    set_uploaded_dataset,
    reset_uploaded_dataset
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Data Workspace | ProductPulse",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("Data Workspace")

st.caption(
    "Inspect your product data, review data quality "
    "and upload your own datasets."
)

st.divider()


# --------------------------------------------------
# DATASET SELECTION
# --------------------------------------------------

st.subheader("Dataset selection")

st.write(
    "Use the built-in synthetic dataset or upload your "
    "own compatible CSV files."
)

dataset_mode = st.radio(
    "Choose your data source",
    [
        "Built-in synthetic dataset",
        "Upload my own dataset"
    ],
    index=1 if DATASET_KEY in st.session_state else 0,
    horizontal=True
)


# --------------------------------------------------
# BUILT-IN DATASET
# --------------------------------------------------

if dataset_mode == "Built-in synthetic dataset":

    reset_uploaded_dataset()

    users, events, features = load_datasets()

    dataset_name = "Built-in synthetic dataset"


# --------------------------------------------------
# UPLOADED DATASET
# --------------------------------------------------

else:

    users_file = st.file_uploader(
        "Upload users.csv",
        type=["csv"],
        key="users_upload"
    )

    events_file = st.file_uploader(
        "Upload events.csv",
        type=["csv"],
        key="events_upload"
    )

    features_file = st.file_uploader(
        "Upload features.csv",
        type=["csv"],
        key="features_upload"
    )

    uploaded_files = [
        users_file,
        events_file,
        features_file
    ]

    if all(file is not None for file in uploaded_files):

        try:

            uploaded_users = pd.read_csv(users_file)
            uploaded_events = pd.read_csv(events_file)
            uploaded_features = pd.read_csv(features_file)

            if "signup_date" in uploaded_users.columns:

                uploaded_users["signup_date"] = pd.to_datetime(
                    uploaded_users["signup_date"],
                    errors="coerce"
                )

            if "event_timestamp" in uploaded_events.columns:

                uploaded_events["event_timestamp"] = pd.to_datetime(
                    uploaded_events["event_timestamp"],
                    errors="coerce"
                )

            if "release_date" in uploaded_features.columns:

                uploaded_features["release_date"] = pd.to_datetime(
                    uploaded_features["release_date"],
                    errors="coerce"
                )

            upload_errors, upload_warnings = validate_datasets(
                uploaded_users,
                uploaded_events,
                uploaded_features
            )

            if upload_errors:

                st.error(
                    "Uploaded dataset failed validation. "
                    "The previously active dataset has been retained."
                )

                for error in upload_errors:
                    st.write(f"• {error}")

            else:

                set_uploaded_dataset(
                    uploaded_users,
                    uploaded_events,
                    uploaded_features
                )

                st.success(
                    "Uploaded dataset validated successfully "
                    "and is now active."
                )

                if upload_warnings:

                    with st.expander(
                        "Upload data quality observations"
                    ):

                        for warning in upload_warnings:
                            st.write(f"• {warning}")

        except Exception as error:

            st.error(
                f"Unable to read the uploaded files: {error}"
            )

    elif any(file is not None for file in uploaded_files):

        st.warning(
            "Please upload all three CSV files together. "
            "Your previously active dataset will be retained."
        )

    users, events, features = get_active_datasets()

    if DATASET_KEY in st.session_state:
        dataset_name = "Uploaded dataset"
    else:
        dataset_name = "Built-in synthetic dataset"


# --------------------------------------------------
# ACTIVE DATASET STATUS
# --------------------------------------------------

st.info(
    f"Currently viewing: **{dataset_name}**"
)


# --------------------------------------------------
# NORMALIZE ACTIVE DATA
# --------------------------------------------------

users = users.copy()
events = events.copy()
features = features.copy()

if "event_timestamp" in events.columns:

    events["event_timestamp"] = pd.to_datetime(
        events["event_timestamp"],
        errors="coerce"
    )

if "signup_date" in users.columns:

    users["signup_date"] = pd.to_datetime(
        users["signup_date"],
        errors="coerce"
    )

if "release_date" in features.columns:

    features["release_date"] = pd.to_datetime(
        features["release_date"],
        errors="coerce"
    )


# --------------------------------------------------
# DATASET OVERVIEW
# --------------------------------------------------

st.divider()

st.subheader("Dataset overview")

total_users = len(users)
total_events = len(events)
total_features = len(features)

if (
    "event_type" in events.columns
    and "user_id" in events.columns
):

    feature_events = events[
        events["event_type"] == "feature_used"
    ]

    active_users = feature_events["user_id"].nunique()

else:

    active_users = 0

if "session_id" in events.columns:

    total_sessions = events["session_id"].nunique()

else:

    total_sessions = 0

if (
    "event_timestamp" in events.columns
    and events["event_timestamp"].notna().any()
):

    first_event = events["event_timestamp"].min()
    last_event = events["event_timestamp"].max()

    date_range = (
        f"{first_event:%d %b %Y} – {last_event:%d %b %Y}"
    )

else:

    date_range = "Unavailable"


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total users", f"{total_users:,}")
col2.metric("Total events", f"{total_events:,}")
col3.metric("Total features", f"{total_features:,}")
col4.metric("Feature-engaged users", f"{active_users:,}")

col5, col6 = st.columns(2)

col5.metric("Recorded sessions", f"{total_sessions:,}")
col6.metric("Data coverage", date_range)


# --------------------------------------------------
# DATA QUALITY
# --------------------------------------------------

st.divider()

st.subheader("Data quality assessment")

errors, warnings = validate_datasets(
    users,
    events,
    features
)

quality_col1, quality_col2, quality_col3 = st.columns(3)

quality_col1.metric("Validation errors", len(errors))
quality_col2.metric("Warnings", len(warnings))
quality_col3.metric(
    "Validation status",
    "Passed" if not errors else "Failed"
)

if errors:

    st.error(
        "Critical data quality issues were detected."
    )

    for error in errors:
        st.write(f"• {error}")

else:

    st.success(
        "No critical data integrity issues detected."
    )

if warnings:

    with st.expander("View data quality observations"):

        for warning in warnings:
            st.write(f"• {warning}")


# --------------------------------------------------
# DATASET BREAKDOWN
# --------------------------------------------------

st.divider()

st.subheader("Dataset breakdown")

breakdown_col1, breakdown_col2, breakdown_col3 = st.columns(3)

with breakdown_col1:

    st.markdown("**Users dataset**")
    st.write(f"Rows: {len(users):,}")
    st.write(f"Columns: {len(users.columns)}")
    st.caption("User profiles and signup information.")

with breakdown_col2:

    st.markdown("**Events dataset**")
    st.write(f"Rows: {len(events):,}")
    st.write(f"Columns: {len(events.columns)}")
    st.caption("Recorded product interactions.")

with breakdown_col3:

    st.markdown("**Features dataset**")
    st.write(f"Rows: {len(features):,}")
    st.write(f"Columns: {len(features.columns)}")
    st.caption("Product feature definitions and release dates.")


# --------------------------------------------------
# DATA PREVIEW AND SEARCH
# --------------------------------------------------

st.divider()

st.subheader("Explore dataset records")

selected_dataset = st.selectbox(
    "Choose a dataset",
    [
        "Users",
        "Events",
        "Features"
    ]
)

preview_map = {
    "Users": users,
    "Events": events,
    "Features": features
}

selected_data = preview_map[selected_dataset]

st.caption(
    f"Search records across all columns in the "
    f"{selected_dataset} dataset."
)

search_query = st.text_input(
    "Search records",
    placeholder="Enter a user ID, event type, feature name, country...",
    key="dataset_record_search"
)

# Search across every column using case-insensitive,
# literal text matching.
if search_query.strip():

    search_mask = selected_data.astype(str).apply(
        lambda column: column.str.contains(
            search_query.strip(),
            case=False,
            regex=False,
            na=False
        )
    ).any(axis=1)

    filtered_data = selected_data.loc[search_mask].copy()

else:

    filtered_data = selected_data.copy()

total_matches = len(filtered_data)
display_limit = 100

st.caption(
    f"Found {total_matches:,} matching records "
    f"out of {len(selected_data):,} total records."
)

if filtered_data.empty:

    st.info(
        "No matching records were found. "
        "Try another search term."
    )

else:

    st.caption(
        f"Displaying up to {display_limit} matching records."
    )

    st.dataframe(
        filtered_data.head(display_limit),
        width="stretch",
        hide_index=True
    )

    if total_matches > display_limit:

        st.caption(
            f"Showing the first {display_limit:,} of "
            f"{total_matches:,} matching records. "
            "Refine your search to narrow the results."
        )


# --------------------------------------------------
# DATA INTERPRETATION NOTE
# --------------------------------------------------

st.divider()

st.caption(
    "ProductPulse uses feature_used events to calculate "
    "feature-engaged users. Other event types are not "
    "counted as feature engagement."
)
