import streamlit as st

from screens.home import show_home
from screens.appliance_manager import show_appliance_manager
from screens.energy_dashboard import show_energy_dashboard
from screens.energy_calculator import show_energy_calculator
from screens.AI_energy_advisor import show_ai_energy_advisor
from screens.electrical_safety import show_electrical_safety
from services.storage import get_records
from screens.energy_alerts import show_energy_alerts
from services.notifications import check_energy_notifications
from utils.navigation import sidebar
from screens.meter_reading import show_meter_readings
# -----------------------------------
# APPLICATION CONFIGURATION
# -----------------------------------
st.set_page_config(page_title="Household Energy Advisor", page_icon="⚡", layout="wide")
# -----------------------------------
# INITIALIZE APPLICATION STATE
# -----------------------------------
if "appliances" not in st.session_state:
    st.session_state.appliances = get_records("appliances")

# # -----------------------------------
# # SIDEBAR NAVIGATION
# # -----------------------------------
# st.sidebar.title("Energy Advisor")
# st.sidebar.caption("Monitor your electricity usage")
# st.sidebar.divider()
# menu=st.sidebar.radio(
#     "Main Menu",
#     ["Home",
#      "Energy Dashboard",
#      "Appliance Manager",
#      "Energy Calculator",
#      "AI Energy Advisor"]
# )
# -----------------------------------
# MENU MANIPULATION
# -----------------------------------
menu = sidebar()

# check for energy reminders 
check_energy_notifications()


if menu == "Home":
    show_home()

elif menu == "Energy Dashboard":
    show_energy_dashboard()

elif menu == "Appliance Manager":
    show_appliance_manager()

elif menu == "Energy Calculator":
    show_energy_calculator()

elif menu == "AI Energy Advisor":
    show_ai_energy_advisor()

elif menu == "Electrical Safety":
    show_electrical_safety()

elif menu == "Energy Alerts":
    show_energy_alerts()
    
elif menu == "Meter Readings":
    show_meter_readings()    



# -----------------------------------
# FOOTER
# -----------------------------------
# Application footer
st.divider()

st.markdown(
    """
    <div style="
        background-color: #FFFFFF;
        color: #333333;
        padding: 12px;
        border-radius: 10px;
        text-align: center;
        font-size: 13px;
        font-weight: 500;
    ">
        Household Energy Advisor 2026 — Group 15
    </div>
    """,
    unsafe_allow_html=True,
)
