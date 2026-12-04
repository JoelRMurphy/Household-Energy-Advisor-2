import streamlit as st 


def calculate_appliance_energy(
    kilowatts, quantity, hours, days, rate
):
    """Calculate appliance energy usage and estimated cost."""

    daily_kwh = kilowatts * quantity * hours
    period_kwh = daily_kwh * days
    yearly_kwh = daily_kwh * 365

    daily_cost = daily_kwh * rate
    period_cost = period_kwh * rate
    yearly_cost = yearly_kwh * rate

    return {
        "daily_kwh": daily_kwh,
        "period_kwh": period_kwh,
        "yearly_kwh": yearly_kwh,
        "daily_cost": daily_cost,
        "period_cost": period_cost,
        "yearly_cost": yearly_cost
    }


def calculate_consumption(previous_kwh, current_kwh):
    """Calculate usage between two meter readings."""

    if previous_kwh < 0 or current_kwh < 0:
        raise ValueError("Meter readings cannot be negative.")

    if current_kwh < previous_kwh:
        raise ValueError(
            "Current reading is less than the previous reading."
        )

    return round(current_kwh - previous_kwh, 3)


def estimate_energy_charge(consumption_kwh, rate_per_kwh):
    """Calculate an estimated energy-only charge."""

    if consumption_kwh < 0 or rate_per_kwh < 0:
        raise ValueError("Values cannot be negative.")

    return round(consumption_kwh * rate_per_kwh, 2)


def watts_from_volts_amps(volts, amps, power_factor=1.0):
    """Estimate real power for a single-phase AC load."""

    if volts < 0 or amps < 0 or not 0 < power_factor <= 1:
        raise ValueError("Invalid electrical values.")

    return round(volts * amps * power_factor, 2)
