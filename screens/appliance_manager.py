import streamlit as st
import pandas as pd

from services.storage import get_records, add_record, delete_record
from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)


def show_appliance_manager():

    apply_page_style("appliances.png")

    page_header(
        "Appliance Manager",
        "Register and manage your household appliances "
        "to better understand their electricity consumption.",
    )

    with page_container():
        show_appliance_content()


def show_appliance_content():
    st.markdown(
        """
        <style>
        .st-key-page_content [data-testid="stFormSubmitButton"] button,
        .st-key-page_content [data-testid="stFormSubmitButton"] button:hover,
        .st-key-page_content [data-testid="stFormSubmitButton"] button:focus,
        .st-key-page_content [data-testid="stFormSubmitButton"] button:active {
            background-color: #FFFFFF !important;
            color: #252525 !important;
            border: 1px solid #252525 !important;
            box-shadow: none !important;
        }

        .st-key-page_content [data-testid="stFormSubmitButton"] button p {
            color: #252525 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------
    # ADD NEW APPLIANCE
    # -----------------------------------
    st.subheader("Add a new appliance")

    with st.form(
        "for_appliance", clear_on_submit=True
    ):  # takes everything into one form (for_appliance : key name used to track form)
        name = st.text_input("Enter appliance name: ")

        quantity = st.number_input("Enter quantity of item: ", min_value=1)

        kilowatts = st.number_input("Enter appliance power (kW): ", min_value=0.01)

        hours = st.number_input("Enter hours run: ", min_value=0.1, max_value=24.0)

        submitted = st.form_submit_button("Add appliance")

    # save appliance to appliances
    if submitted:
        if name.strip() == "":
            st.error("Please enter an appliance name. ")
        else:
            appliance = {
                "name": name,
                "quantity": quantity,
                "kilowatts per hour": kilowatts,
                "hours": hours,
            }
            add_record("appliances", appliance)
            st.session_state.appliances = get_records("appliances")
            st.rerun()

    # create a table using pandas
    st.divider()
    st.subheader("All Appliances")
    appliances = st.session_state.appliances

    if len(appliances) > 0:  # validation
        table = pd.DataFrame(appliances)
        table = table[
            ["name", "quantity", "kilowatts per hour", "hours"]
        ]  # table headings
        table.columns = ["Appliances", "Quantity", "Kilowatts", "Hours"]

        st.dataframe(table, width="stretch", hide_index=True)  # hides index column

        # Delete Appliance
        st.subheader("Delete appliance")
        select = st.selectbox(
            "Select an appliance to delete",
            range(
                len(appliances)
            ),  # goes through each appliance return their index number
            format_func=lambda i: f"{appliances[i]['name']} ({appliances[i]['kilowatts per hour']} kW, {appliances[i]['hours']} hrs)",
        )  # receives index number as i, searches index value
        # returns value stored under "name" etc.

        if st.button("delete"):
            appliance_id = appliances[select]["id"]

            delete_record("appliances", appliance_id)

            st.session_state.appliances = get_records("appliances")
            st.rerun()

    else:
        st.write("No appliances added")
