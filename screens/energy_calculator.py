import streamlit as st

from calculations import calculate_appliance_energy
from services.storage import add_record
from datetime import datetime
from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)


def show_energy_calculator():

    apply_page_style("calculator.png")

    page_header(
        "Energy Calculator",
        "Calculate appliance electricity consumption "
        "and estimate your household energy expenses."
    )

    with page_container():
        show_calculator_content()


def show_calculator_content():

    st.subheader("Convert watts to kilowatt-hours(kwh).")
    watts = st.number_input("Enter the watts of the appliance: ", min_value=0.0)

    colu1, colu2 = st.columns(2)
    with colu1:
        used_hours = st.number_input(
            "Enter the number of hours used: ", min_value=0, max_value=23
        )
    with colu2:
        used_minutes = st.number_input(
            "Enter the number of minutes used: ", min_value=0, max_value=59
        )

    total_hours = used_hours + (
        used_minutes / 60
    )  # convert minutes and hours to total hours

    kwh = (watts * total_hours) / 1000  # 1000 watts = 1 kilowatt
    st.write(f"{watts} watts converted to kilowatts per hour is {kwh:.4f} kwh.")

    st.subheader("Enter appliance details and rates")
    col1, col2 = st.columns(2)

    with col1:
        appliance_name = st.text_input("Enter appliance name: ")
        kilowatts = st.number_input(
            "Enter appliance power (kW): ",
            min_value=0.001,
            value=0.100,
            format="%.3f",
        )  # 0.100 kw = 100 watts
        quantity = st.number_input("Enter quantity of item: ", min_value=1)

    with col2:
        hours = st.number_input(
            "Enter hours used per day: ", min_value=0.0, max_value=24.0
        )
        days = st.number_input(
            "Enter the number of days in billing cycle: ",
            min_value=1,
            max_value=366,
            value=30,
        )
        rate = st.number_input(
            "Enter estimated electricity rater (JMD/kWh): ", min_value=0.01, value=55.5
        )

    # daily kilowatt formula= kilowatts * quantity * hours
    results = calculate_appliance_energy(kilowatts, quantity, hours, days, rate)

    daily_kwh = results["daily_kwh"]
    monthly_kwh = results["period_kwh"]
    yearly_kwh = results["yearly_kwh"]

    daily_cost = results["daily_cost"]
    monthly_cost = results["period_cost"]
    yearly_cost = results["yearly_cost"]

    st.divider()
    st.subheader(
        f"Estimated Usage and JPS Bill Cost for {appliance_name or 'Appliance'}"
    )

    co1, co2, co3 = st.columns(3, border=True)

    co1.metric("Daily Energy", f"{daily_kwh:.4f} kwh")
    co2.metric(f"Energy for {days} days", f"{monthly_kwh:.4f} kwh")
    co3.metric("Yearly Energy", f"{yearly_kwh:.4f} kwh")

    c1, c2, c3 = st.columns(3, border=True)

    c1.metric("Daily Cost", f"${daily_cost:,.2f}")
    c2.metric(f"{days} Day JPS Bill", f"${monthly_cost:,.2f}")
    c3.metric(f"Yearly Cost", f"${yearly_cost:,.2f}")

    st.divider()

    if st.button("Save Calculation", icon=":material/save:"):

        if not appliance_name.strip():
            st.warning("Please enter an appliance name.")

        elif hours <= 0:
            st.warning("Please enter the operating hours.")

        else:
            calculation_record = {
                "appliance_name": appliance_name.strip(),
                "kilowatts": kilowatts,
                "quantity": quantity,
                "hours_per_day": hours,
                "billing_days": days,
                "rate_per_kwh": rate,
                "daily_kwh": daily_kwh,
                "period_kwh": monthly_kwh,
                "yearly_kwh": yearly_kwh,
                "daily_cost": daily_cost,
                "period_cost": monthly_cost,
                "yearly_cost": yearly_cost,
                "date_saved": datetime.now().isoformat(timespec="seconds"),
            }

            add_record("calculations", calculation_record)

            st.success(f"Calculation for {appliance_name} " "saved successfully!")
