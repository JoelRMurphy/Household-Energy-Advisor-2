import streamlit as st
from datetime import datetime
from pathlib import Path

from services.storage import get_records, update_record

SOUND_PATH = Path(__file__).resolve().parent.parent / "assets" / "pad_confirm.wav"


@st.fragment(run_every="5s")
def check_energy_notifications():

    alerts = get_records("alerts")

    now = datetime.now()

    due_alerts = []
    new_alerts = []

    # Identify due and incomplete reminders

    for alert in alerts:

        if alert.get("completed", False):
            continue

        if alert.get("dismissed", False):
            continue

        reminder_datetime = datetime.fromisoformat(
            f"{alert['reminder_date']}T{alert['reminder_time']}"
        )

        if reminder_datetime <= now:

            due_alerts.append(alert)

            if not alert.get("notified", False):
                new_alerts.append(alert)

    # Play notification sound for newly due reminders

    if new_alerts:

        for alert in new_alerts:

            st.toast(
                f"Energy Reminder: {alert['title']}",
                icon=":material/notifications:",
            )

            update_record(
                "alerts",
                alert["id"],
                {"notified": True},
            )

        if SOUND_PATH.is_file():

            st.audio(
                str(SOUND_PATH),
                format="audio/wav",
                autoplay=True,
            )

        else:

            st.warning("Notification sound file is missing.")

    # Display persistent notification banners

    for alert in due_alerts:

        notification_key = (
            f"{alert['id']}_" f"{alert['reminder_date']}_" f"{alert['reminder_time']}"
        )

        with st.container(border=True):

            st.warning(
                "Energy Reminder — Attention Required!",
                icon=":material/notifications_active:",
            )

            st.markdown(f"**{alert['title']}**")

            st.caption(
                f"Scheduled date: {alert['reminder_date']} | "
                f"Time: {alert['reminder_time']}"
            )

            if alert.get("notes"):

                st.write(alert["notes"])

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "View Reminders",
                    icon=":material/notifications:",
                    key=f"view_{notification_key}",
                    type="primary",
                    width="stretch",
                ):

                    st.session_state["page_selector"] = "Energy Alerts"

                    st.rerun()

            with col2:

                if st.button(
                    "Dismiss",
                    icon=":material/close:",
                    key=f"dismiss_{notification_key}",
                    width="stretch",
                ):

                    # Save dismissal permanently in JSON

                    updated_alert = update_record(
                        "alerts",
                        alert["id"],
                        {"dismissed": True},
                    )

                    if updated_alert is not None:

                        st.toast(
                            "Reminder notification dismissed.",
                            icon=":material/check_circle:",
                        )

                        st.rerun()

                    else:

                        st.error("Unable to dismiss the reminder.")
