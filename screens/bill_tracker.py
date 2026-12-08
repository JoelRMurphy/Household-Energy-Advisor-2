import streamlit as st
import pandas as pd
from bill_tracker import bill_dataframe, bill_summary, make_bill_record, upsert_bill

def show_bill_tracker():
    st.title("Monthly JPS Bill Tracker")
    st.write("Record your actual Jamaica Public Service bill so you can compare cost and usage over time.")
    if "jps_bills" not in st.session_state: st.session_state.jps_bills = []
    with st.form("jps_bill_form", clear_on_submit=True):
        st.subheader("Add or update a monthly bill")
        month = st.date_input("Billing month", value=pd.Timestamp.today().date().replace(day=1))
        amount = st.number_input("JPS bill amount (J$)", min_value=0.0, step=100.0, format="%.2f")
        kwh = st.number_input("Energy used (kWh)", min_value=0.0, step=1.0, format="%.2f")
        has_due_date = st.checkbox("Add due date")
        due_date = st.date_input("Due date", value=pd.Timestamp.today().date()) if has_due_date else None
        paid = st.checkbox("Bill paid")
        notes = st.text_input("Notes (optional)")
        submitted = st.form_submit_button("Save bill")
    if submitted:
        try:
            bill = make_bill_record(month, amount, kwh, due_date, paid, notes)
            st.session_state.jps_bills = upsert_bill(st.session_state.jps_bills, bill)
            st.success("Bill saved. Saving the same month updates its existing entry.")
        except ValueError as error: st.error(str(error))
    records = st.session_state.jps_bills
    summary = bill_summary(records)
    if not records:
        st.info("No monthly bills recorded yet.")
        return
    st.divider()
    first, second, third = st.columns(3)
    first.metric("Total tracked", f"J${summary['total']:,.2f}")
    second.metric("Average monthly bill", f"J${summary['average']:,.2f}")
    latest = summary["latest"]
    latest_label = pd.to_datetime(latest["month"]).strftime("%B %Y")
    delta = summary["change"]
    third.metric(f"Latest bill ({latest_label})", f"J${latest['amount']:,.2f}", delta=f"J${delta:,.2f}" if delta is not None else None, delta_color="inverse")
    st.subheader("Bill history")
    st.dataframe(bill_dataframe(records), width="stretch", hide_index=True)
    chart = pd.DataFrame(records).sort_values("month")
    chart["month"] = pd.to_datetime(chart["month"]).dt.strftime("%b %Y")
    st.subheader("Monthly bill trend")
    st.line_chart(chart, x="month", y=["amount", "kwh"])
    st.subheader("Remove a bill")
    labels = {record["month"]: pd.to_datetime(record["month"]).strftime("%B %Y") for record in records}
    selected_month = st.selectbox("Select a billing month", list(labels), format_func=labels.get)
    if st.button("Delete selected bill", type="secondary"):
        st.session_state.jps_bills = [record for record in records if record["month"] != selected_month]
        st.rerun()
