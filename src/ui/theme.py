
import streamlit as st


def apply_productpulse_theme():
    """
    Apply the shared ProductPulse visual design.

    Uses Streamlit theme variables so the styling can adapt
    to the selected light or dark application theme.
    """

    st.markdown(
        """
        <style>
        /* -----------------------------------------
           GLOBAL LAYOUT
        ----------------------------------------- */

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        /* -----------------------------------------
           SIDEBAR
        ----------------------------------------- */

        section[data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.15);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1.5rem;
        }

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            font-size: 0.92rem;
        }

        /* -----------------------------------------
           TYPOGRAPHY
        ----------------------------------------- */

        h1, h2, h3 {
            letter-spacing: -0.035em;
        }

        h1 {
            font-weight: 700 !important;
        }

        h2, h3 {
            font-weight: 650 !important;
        }

        /* -----------------------------------------
           KPI METRICS
        ----------------------------------------- */

        div[data-testid="stMetric"] {
            background: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.16);
            border-radius: 12px;
            padding: 18px 20px;
            min-height: 112px;
        }

        div[data-testid="stMetricLabel"] {
            font-size: 0.85rem;
            font-weight: 500;
        }

        div[data-testid="stMetricValue"] {
            font-size: 1.8rem;
            font-weight: 700;
        }

        /* -----------------------------------------
           CONTAINERS AND PANELS
        ----------------------------------------- */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px;
        }

        div[data-testid="stPlotlyChart"] {
            border-radius: 12px;
        }

        /* -----------------------------------------
           BUTTONS
        ----------------------------------------- */

        div.stButton > button {
            border-radius: 8px;
            font-weight: 550;
            transition: border-color 0.15s ease;
        }

        div.stButton > button:hover {
            border-color: var(--primary-color);
        }

        /* -----------------------------------------
           DATA TABLES
        ----------------------------------------- */

        div[data-testid="stDataFrame"] {
            border-radius: 10px;
            overflow: hidden;
        }

        /* -----------------------------------------
           DIVIDERS
        ----------------------------------------- */

        hr {
            border-color: rgba(128, 128, 128, 0.18);
        }

        /* -----------------------------------------
           CAPTIONS
        ----------------------------------------- */

        div[data-testid="stCaptionContainer"] {
            opacity: 0.78;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )
