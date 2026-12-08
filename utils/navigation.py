from pathlib import Path
import streamlit as st


def sidebar():
    """Display the sidebar and return the selected screen."""

    if "page_selector" not in st.session_state:
        st.session_state["page_selector"] = "Home"

    st.markdown(
        """
        <style>

        /* Navigation buttons */
        [data-testid="stSidebar"] .stButton button {
            border: none !important;
            box-shadow: none !important;
            background: transparent;
            justify-content: flex-start !important;
            text-align: left !important;
            padding: 10px 14px;
            border-radius: 8px;
            transition: background-color 0.2s ease,
                        color 0.2s ease;
        }

        /* Left-align button content */
        [data-testid="stSidebar"] .stButton button > div {
            justify-content: flex-start !important;
            text-align: left !important;
        }

        [data-testid="stSidebar"] .stButton button p {
            text-align: left !important;
        }

        /* Hover effect */
        [data-testid="stSidebar"] .stButton button:hover {
            background-color: rgba(255, 112, 67, 0.15);
            color: #FF7043;
        }

        /* Selected page */
        [data-testid="stSidebar"] button[kind="primary"] {
            background-color: #FF7043;
            color: white;
        }

        /* Selected page hover */
        [data-testid="stSidebar"] button[kind="primary"]:hover {
            background-color: #F4511E;
            color: white;
        }

        /* Keyboard accessibility */
        [data-testid="stSidebar"] .stButton button:focus-visible {
            outline: 2px solid #FF7043;
            outline-offset: 2px;
        }

        </style>
    """,
        unsafe_allow_html=True,
    )

    with st.sidebar:

        logo = (
            Path(__file__).resolve().parent.parent / "assets" / "SmartAdvisor_logoo.png"
        )

        if logo.is_file():
            st.image(str(logo), width=140)

        st.title("Smart Advisor")
        st.caption("Add. Track. Save")
        st.subheader("Main Menu")

        screens = {
            "Home": ":material/home:",
            "AI Energy Advisor": ":material/wb_sunny:",
            "Appliance Manager": ":material/kitchen:",
            "Meter Readings": ":material/bolt:",
            "Electrical Safety": ":material/tips_and_updates:",
            "Energy Calculator": ":material/calculate:",
            "Energy Dashboard": ":material/bar_chart:",
            "Energy Alerts": ":material/notifications:",
        }

        for page, icon in screens.items():

            selected = st.session_state["page_selector"] == page

            if st.button(
                page,
                icon=icon,
                key=f"nav_{page}",
                width="stretch",
                type="primary" if selected else "secondary",
            ):
                st.session_state["page_selector"] = page
                st.rerun()

    return st.session_state["page_selector"]
