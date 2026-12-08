import streamlit as st
from datetime import datetime, date, time

from services.storage import (
    add_record,
    get_records,
    update_record,
    delete_record,
)

from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)



# Identify overdue, due today and upcoming reminders


def get_alert_status(alert):

    if alert.get("completed", False):
        return "Completed"

    reminder_datetime = datetime.fromisoformat(
        f"{alert['reminder_date']}T{alert['reminder_time']}"
    )

    now = datetime.now()

    if reminder_datetime <= now:
        return "Overdue"

    elif reminder_datetime.date() == now.date():
        return "Due Today"

    else:
        return "Upcoming"


# Update reminder completion


def update_reminder_completion(alert_id):

    completed = st.session_state[f"alert_{alert_id}"]

    update_record(
        "alerts",
        alert_id,
        {"completed": completed},
    )


# Edit existing reminders


def edit_reminder(alert):

    with st.expander("Edit Reminder", icon=":material/edit:"):

        with st.form(f"edit_form_{alert['id']}"):

            title = st.text_input(
                "Reminder name",
                value=alert["title"],
            )

            categories = [
                "Turn Off Appliance",
                "Energy Saving",
                "Appliance Maintenance",
                "Meter Reading",
                "Electrical Safety",
                "Other",
            ]

            current_category = alert["category"]

            if current_category == "Appliance Maintenaince":
                current_category = "Appliance Maintenance"

            if current_category not in categories:
                current_category = "Other"

            category = st.selectbox(
                "Reminder category",
                categories,
                index=categories.index(current_category),
            )

            col1, col2 = st.columns(2)

            with col1:

                reminder_date = st.date_input(
                    "Reminder date",
                    value=date.fromisoformat(alert["reminder_date"]),
                )

            with col2:

                reminder_time = st.time_input(
                    "Reminder time",
                    value=time.fromisoformat(alert["reminder_time"]),
                    step=60,
                )

            notes = st.text_area(
                "Additional notes",
                value=alert.get("notes", ""),
            )

            submitted = st.form_submit_button("Save Changes")

        if submitted:

            reminder_datetime = datetime.combine(
                reminder_date,
                reminder_time,
            )

            schedule_changed = reminder_date != date.fromisoformat(
                alert["reminder_date"]
            ) or reminder_time != time.fromisoformat(alert["reminder_time"])

            if not title.strip():

                st.warning("Please enter a reminder name.")

            elif schedule_changed and reminder_datetime <= datetime.now():

                st.warning("Please select a future date and time.")

            else:

                updates = {
                    "title": title.strip(),
                    "category": category,
                    "reminder_date": str(reminder_date),
                    "reminder_time": str(reminder_time),
                    "notes": notes,
                    "date_updated": datetime.now().isoformat(timespec="seconds"),
                }

                if schedule_changed:

                    updates["notified"] = False
                    updates["completed"] = False
                    updates["dismissed"] = False

                update_record(
                    "alerts",
                    alert["id"],
                    updates,
                )

                if schedule_changed:

                    st.session_state.pop(
                        f"alert_{alert['id']}",
                        None,
                    )

                st.toast(
                    "Reminder updated successfully!",
                    icon=":material/check_circle:",
                )

                st.rerun()


# Display Energy Alerts page


def show_energy_alerts():

    apply_page_style("alerts.png")

    page_header(
        "Energy Alerts",
        "Create reminders to manage appliance usage "
        "and practise energy-saving habits."
    )

    with page_container():
        show_alerts_content()


def show_alerts_content():

    st.info(
        "These reminders are displayed inside SmartAdvisor. "
        "They do not send notifications while "
        "the application is closed."
    )

    # Reminder summary

    alerts = get_records("alerts")

    upcoming = 0
    due_today = 0
    overdue = 0
    completed_count = 0

    for alert in alerts:

        status = get_alert_status(alert)

        if status == "Upcoming":
            upcoming += 1

        elif status == "Due Today":
            due_today += 1

        elif status == "Overdue":
            overdue += 1

        elif status == "Completed":
            completed_count += 1

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Upcoming", upcoming)
    col2.metric("Due Today", due_today)
    col3.metric("Overdue", overdue)
    col4.metric("Completed", completed_count)

    if overdue > 0:

        st.warning(f"You have {overdue} overdue energy reminder(s).")

    if due_today > 0:

        st.info(f"You have {due_today} energy reminder(s) due today.")

    st.divider()

    # Add energy reminder

    st.subheader("Create Energy Reminder")

    with st.form("energy_alert_form", clear_on_submit=True):

        title = st.text_input(
            "Reminder name",
            placeholder="Turn off the air conditioner",
        )

        category = st.selectbox(
            "Reminder category",
            [
                "Turn Off Appliance",
                "Energy Saving",
                "Appliance Maintenance",
                "Meter Reading",
                "Electrical Safety",
                "Other",
            ],
        )

        col1, col2 = st.columns(2)

        with col1:

            reminder_date = st.date_input(
                "Reminder date",
                value=date.today(),
                min_value=date.today(),
            )

        with col2:

            reminder_time = st.time_input(
                "Reminder time",
                value=time(18, 0),
                step=60,
            )

        notes = st.text_area("Additional notes (optional)")

        submitted = st.form_submit_button("Save Reminder")

    if submitted:

        reminder_datetime = datetime.combine(
            reminder_date,
            reminder_time,
        )

        if not title.strip():

            st.warning("Please enter a reminder name.")

        elif reminder_datetime <= datetime.now():

            st.warning("Please select a future date and time.")

        else:

            reminder = {
                "title": title.strip(),
                "category": category,
                "reminder_date": str(reminder_date),
                "reminder_time": str(reminder_time),
                "notes": notes,
                "completed": False,
                "notified": False,
                "dismissed": False,
                "date_created": datetime.now().isoformat(timespec="seconds"),
            }

            add_record("alerts", reminder)

            st.toast(
                "Energy reminder saved successfully!",
                icon=":material/check_circle:",
            )

            st.rerun()

    # Display saved reminders

    st.divider()

    st.subheader("Saved Energy Reminders")

    if not alerts:

        st.info("No energy reminders have been created yet.")

        return

    # Filter reminders

    selected_filter = st.selectbox(
        "Filter reminders",
        [
            "All Reminders",
            "Upcoming",
            "Due Today",
            "Overdue",
            "Completed",
        ],
    )

    filtered_alerts = []

    for alert in alerts:

        if (
            selected_filter == "All Reminders"
            or get_alert_status(alert) == selected_filter
        ):

            filtered_alerts.append(alert)

    if not filtered_alerts:

        st.info("No reminders match the selected filter.")

        return

    # Sort reminders by completion and due date

    filtered_alerts.sort(
        key=lambda alert: (
            alert.get("completed", False),
            alert["reminder_date"],
            alert["reminder_time"],
        )
    )

    for alert in filtered_alerts:

        with st.container(border=True):

            st.write(f"**{alert['title']}**")

            status = get_alert_status(alert)

            if status == "Completed":

                st.success("Completed")

            elif status == "Overdue":

                st.error("Overdue")

            elif status == "Due Today":

                st.warning("Due Today")

            else:

                st.info("Upcoming")

            st.caption(
                f"Category: {alert['category']} | "
                f"Date: {alert['reminder_date']} | "
                f"Time: {alert['reminder_time']}"
            )

            # Display notification dismissal status

            if alert.get("dismissed", False) and not alert.get("completed", False):

                st.caption("Notification dismissed — reminder not completed.")

            if alert.get("notes"):

                st.write(alert["notes"])

            col1, col2 = st.columns(2)

            with col1:

                st.checkbox(
                    "Completed",
                    value=alert.get("completed", False),
                    key=f"alert_{alert['id']}",
                    on_change=update_reminder_completion,
                    args=(alert["id"],),
                )

            with col2:

                if st.button(
                    "Delete",
                    icon=":material/delete:",
                    key=f"delete_{alert['id']}",
                ):

                    delete_record(
                        "alerts",
                        alert["id"],
                    )

                    st.rerun()

            edit_reminder(alert)
