
import streamlit as st

from src.data.loader import load_datasets


DATASET_KEY = "productpulse_uploaded_dataset"


def set_uploaded_dataset(users, events, features):
    """Store uploaded datasets for use across all application pages."""

    st.session_state[DATASET_KEY] = (
        users.copy(),
        events.copy(),
        features.copy()
    )


def get_active_datasets():
    """Return uploaded data if available; otherwise use sample data."""

    if DATASET_KEY in st.session_state:
        return st.session_state[DATASET_KEY]

    return load_datasets()


def reset_uploaded_dataset():
    """Clear uploaded data and restore the built-in dataset."""

    st.session_state.pop(DATASET_KEY, None)
