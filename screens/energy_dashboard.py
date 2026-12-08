import streamlit as st
import pandas as pd
from services.storage import get_records
from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)


def show_energy_dashboard():

    apply_page_style("dashboard.png")

    page_header(
        "Energy Dashboard",
        "Monitor your household electricity consumption, "
        "estimated expenses and appliance energy usage."
    )

    with page_container():
        show_dashboard_content()


def show_dashboard_content(): 

    st.divider()

    show_meter_consumption()

    st.divider()

    if not st.session_state.get("appliances"):
        st.warning("No appliances added as yet")

        st.divider()
        show_saved_calculations()
        return

    elec_rate = st.number_input(
        "Enter estimated electricity rate ($ JMD/kWh): ", min_value=0.01, value=55.0
    )
    reduction = st.slider(
        "Enter target usage reduction (%): ", min_value=1, max_value=50
    )

    appliances = st.session_state.appliances
    dashboard_data = []

    total_kwh = 0
    total_cost = 0
    total_savings = 0

    highest_name = ""
    highest_cost = 0

    for item in appliances:
        # formula for monthly kwh= kwh * quantity * hours per day * 30 days
        monthly_kwh = item["kilowatts per hour"] * item["quantity"] * item["hours"] * 30
        monthly_cost = monthly_kwh * elec_rate
        cost_per_item = monthly_cost / item["quantity"]
        savings = monthly_cost * (reduction / 100)

        total_kwh = total_kwh + monthly_kwh
        total_cost = total_cost + monthly_cost
        total_savings = total_savings + savings

        if monthly_cost > highest_cost:
            highest_cost = monthly_cost
            highest_name = item["name"]

        dashboard_data.append(
            {
                "Appliance": item["name"],
                "Quantity": item["quantity"],
                "Power (kW) ": item["kilowatts per hour"],
                "Monthly (kWh)": round(monthly_kwh, 2),
                "Cost per item": round(cost_per_item, 2),
                "Total cost": round(monthly_cost, 2),
                "Potential Savings": round(savings, 2),
            }
        )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Monthly Usage", f"{total_kwh:.2f} kWh")
    col2.metric("Estimated Monthly Cost", f"${total_cost:.2f}")
    col3.metric(
        "Highest Cost Appliance",
        highest_name,
        f"${highest_cost:.2f}",
        delta_color="off",
    )  # delta_color="off" gets rid of arrow on highest cost
    col4.metric("Potential Savings", f"${total_savings:.2f}")

    table = pd.DataFrame(
        dashboard_data
    )  # converts dashboard_data into a dataframe for charts

    st.divider()
    st.subheader("User Monthly Consumption")
    st.bar_chart(table, x="Appliance", y="Monthly (kWh)")

    st.divider()
    st.subheader("Monthly cost and Potential Savings")
    st.bar_chart(table, x="Appliance", y=["Total cost", "Potential Savings"])

    st.divider()
    st.subheader("Cost Per Appliance Breakdown")
    st.dataframe(table, width="stretch", hide_index=True)

    st.divider()
    show_saved_calculations()


# retrieves and displays the information saved in the appliance manager
def show_saved_calculations():

    st.subheader("Saved Energy Calculations")

    saved_calculations = get_records("calculations")

    if not saved_calculations:
        st.info("No saved energy calculations yet.")
        return

    latest = saved_calculations[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric("Saved Calculations", len(saved_calculations))

    col2.metric("Latest Appliance", latest["appliance_name"])

    col3.metric("Latest Estimated Cost", f"J${latest['period_cost']:,.2f}")

    table = pd.DataFrame(saved_calculations)

    table = table[
        [
            "appliance_name",
            "quantity",
            "kilowatts",
            "hours_per_day",
            "billing_days",
            "daily_kwh",
            "period_kwh",
            "period_cost",
            "date_saved",
        ]
    ]

    table.columns = [
        "Appliance",
        "Quantity",
        "Power (kW)",
        "Daily Hours",
        "Billing Days",
        "Daily Energy (kWh)",
        "Period Energy (kWh)",
        "Estimated Cost (JMD)",
        "Date Saved",
    ]

    st.dataframe(table, width="stretch", hide_index=True)

    st.caption(
        "Saved calculations are individual estimates "
        "and are not included in registered appliance totals."
    )


def show_meter_consumption():

    st.subheader("Recorded Electricity Consumption")

    readings = get_records("meter_readings")

    if not readings:

        st.info("No electricity meter readings recorded yet.")

        return

    readings = sorted(
        readings,
        key=lambda item: (
            item["reading_date"],
            item["date_saved"],
        ),
    )

    latest = readings[-1]

    consumption = latest.get("consumption_kwh")
    estimated_cost = latest.get("estimated_cost")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Current Meter Reading",
        f"{latest['current_reading']:,.2f} kWh",
    )

    col2.metric(
        "Latest Period Consumption",
        f"{consumption:,.2f} kWh" if consumption is not None else "Baseline",
    )

    col3.metric(
        "Estimated Energy Cost",
        f"J${estimated_cost:,.2f}" if estimated_cost is not None else "N/A",
    )

    # Display recorded consumption

    consumption_records = [
        reading for reading in readings if reading.get("consumption_kwh") is not None
    ]

    if consumption_records:

        table = pd.DataFrame(consumption_records)

        table["Reading Date"] = pd.to_datetime(table["reading_date"])

        table["Consumption (kWh)"] = table["consumption_kwh"]

        st.bar_chart(
            table,
            x="Reading Date",
            y="Consumption (kWh)",
        )

    else:

        st.info(
            "Record another meter reading to begin " "tracking electricity consumption."
        )

    st.caption(
        "Recorded meter consumption is separate from "
        "estimated appliance consumption."
    )
