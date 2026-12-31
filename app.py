
import streamlit as st

from src.ui.theme import apply_productpulse_theme


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="ProductPulse",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# SHARED VISUAL THEME
# --------------------------------------------------

apply_productpulse_theme()


# --------------------------------------------------
# CENTRAL NAVIGATION
# --------------------------------------------------

pages = {
    "WORKSPACE": [
        st.Page(
            "pages/1_Overview.py",
            title="Overview",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            "pages/2_User_Behaviour.py",
            title="User Behaviour",
            icon=":material/groups:",
        ),
        st.Page(
            "pages/3_Feature_Performance.py",
            title="Feature Performance",
            icon=":material/monitoring:",
        ),
        st.Page(
            "pages/4_Insights.py",
            title="Insights",
            icon=":material/lightbulb:",
        ),
        st.Page(
            "pages/5_Recommendations.py",
            title="Recommendations",
            icon=":material/target:",
        ),
    ],
    "DATA": [
        st.Page(
            "pages/6_Data_Workspace.py",
            title="Data Workspace",
            icon=":material/database:",
        ),
    ],
}


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

navigation = st.navigation(
    pages,
    position="sidebar",
)

navigation.run()
