# Supports specialized meter OCR and manual meter reading entry

import streamlit as st
import pandas as pd
import hashlib

from datetime import datetime, date

from services.storage import get_records, add_record

from services.ocr_service import (
    scan_meter_reading,
    crop_meter_display,
)

from calculations import (
    calculate_consumption,
    estimate_energy_charge,
)

from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)

# Reset previous scanning results


def reset_meter_scan():

    keys = [
        "meter_scan_result",
        "meter_current_reading",
        "manual_meter_reading",
        "meter_candidate",
        "meter_last_candidate",
        "meter_confirmed",
    ]

    for key in keys:
        st.session_state.pop(key, None)


# Reset confirmation when the reading changes


def reset_confirmation():

    st.session_state["meter_confirmed"] = False


# Display Meter Readings page


def show_meter_readings():

    apply_page_style("Meter_Close-Up.png")

    page_header(
        "Meter Readings",
        "Track your household electricity consumption "
        "by scanning your electricity meter or manually "
        "entering your meter readings.",
    )

    with page_container():

        show_meter_content()


def show_meter_content():

    # Reset input fields after saving a reading

    if st.session_state.pop("meter_saved", False):

        reset_meter_scan()

        st.session_state.pop(
            "meter_previous_reading",
            None,
        )

        st.session_state.pop(
            "meter_has_previous",
            None,
        )

        st.session_state["meter_upload_version"] = (
            st.session_state.get("meter_upload_version", 0) + 1
        )

    # Retrieve saved meter readings

    readings = get_records("meter_readings")

    readings = sorted(
        readings,
        key=lambda item: (
            item["reading_date"],
            item["date_saved"],
        ),
    )

    latest_reading = readings[-1] if readings else None

    # Meter reading summary

    col1, col2, col3 = st.columns(3)

    if latest_reading:

        col1.metric(
            "Latest Meter Reading",
            f"{latest_reading['current_reading']:,.2f} kWh",
        )

        consumption = latest_reading.get("consumption_kwh")

        cost = latest_reading.get("estimated_cost")

        col2.metric(
            "Latest Period Consumption",
            f"{consumption:,.2f} kWh" if consumption is not None else "Baseline",
        )

        col3.metric(
            "Estimated Energy Cost",
            f"J${cost:,.2f}" if cost is not None else "Not available",
        )

    else:

        col1.metric(
            "Latest Meter Reading",
            "Not recorded",
        )

        col2.metric(
            "Latest Period Consumption",
            "N/A",
        )

        col3.metric(
            "Estimated Energy Cost",
            "N/A",
        )

    st.divider()

    st.subheader("Record a Meter Reading")

    entry_method = st.radio(
        "Select reading method",
        ["Scan Meter Image", "Manual Entry"],
        horizontal=True,
        key="meter_entry_method",
        on_change=reset_meter_scan,
    )

    meter_type = st.selectbox(
        "Electricity meter type",
        [
            "Digital LCD Meter",
            "Analogue Rolling-Number Meter",
            "Analogue Dial Meter",
        ],
        key="meter_type",
        on_change=reset_meter_scan,
    )

    detected_reading = None

    scan_completed = False

    # Scan electricity meter image

    if entry_method == "Scan Meter Image":

        if meter_type == "Digital LCD Meter":

            st.info("Upload a clear photograph showing " "the digital kWh display.")

        elif meter_type == "Analogue Rolling-Number Meter":

            st.info(
                "Upload a clear photograph showing "
                "the numerical register on your meter."
            )

        else:

            st.info(
                "Pointer-based analogue meters require "
                "manual interpretation of the dials. "
                "Upload a photograph for reference."
            )

        upload_version = st.session_state.get(
            "meter_upload_version",
            0,
        )

        uploaded_image = st.file_uploader(
            "Upload electricity meter photograph",
            type=["jpg", "jpeg", "png"],
            key=f"meter_image_{upload_version}",
            on_change=reset_meter_scan,
        )

        if uploaded_image is not None:

            image_bytes = uploaded_image.getvalue()

            image_id = hashlib.sha256(image_bytes).hexdigest()

            st.image(
                uploaded_image,
                caption="Uploaded electricity meter",
                width=400,
            )

            crop_bounds = None

            valid_crop = True

            if meter_type != "Analogue Dial Meter":

                st.subheader("Meter Display Detection")

                detection_method = st.radio(
                    "Select display detection method",
                    [
                        "Automatic Detection",
                        "Manual Crop",
                    ],
                    horizontal=True,
                    key="meter_detection_method",
                    on_change=reset_meter_scan,
                )

                if detection_method == "Manual Crop":

                    st.caption(
                        "Adjust the sliders until only "
                        "the actual meter reading is visible "
                        "in the cropped preview."
                    )

                    horizontal_crop = st.slider(
                        "Horizontal display boundaries (%)",
                        min_value=0,
                        max_value=100,
                        value=(25, 75),
                        key=f"meter_horizontal_{image_id}",
                        on_change=reset_meter_scan,
                    )

                    vertical_crop = st.slider(
                        "Vertical display boundaries (%)",
                        min_value=0,
                        max_value=100,
                        value=(35, 60),
                        key=f"meter_vertical_{image_id}",
                        on_change=reset_meter_scan,
                    )

                    crop_bounds = {
                        "left": horizontal_crop[0],
                        "right": horizontal_crop[1],
                        "top": vertical_crop[0],
                        "bottom": vertical_crop[1],
                    }

                    try:

                        cropped_display = crop_meter_display(
                            image_bytes,
                            **crop_bounds,
                        )

                        st.image(
                            cropped_display,
                            caption="Selected meter display",
                            channels="BGR",
                            width=400,
                        )

                    except ValueError as error:

                        valid_crop = False

                        st.warning(str(error))

                # Scan the selected meter display

                if st.button(
                    "Scan Meter Reading",
                    icon=":material/document_scanner:",
                    disabled=not valid_crop,
                ):

                    reset_meter_scan()

                    with st.spinner("Locating and scanning meter display..."):

                        try:

                            scan_result = scan_meter_reading(
                                image_bytes,
                                meter_type=meter_type,
                                crop_bounds=crop_bounds,
                            )

                            st.session_state["meter_scan_result"] = scan_result

                        except Exception as error:

                            st.error(f"OCR error: {error}")

                # Display scanning results

                scan_result = st.session_state.get("meter_scan_result")

                if scan_result is not None:

                    st.divider()

                    st.subheader("Detected Meter Display")

                    display_image = scan_result.get("display_image")

                    if display_image is not None:

                        st.image(
                            display_image,
                            caption="Display used for OCR recognition",
                            channels="BGR",
                            width=400,
                        )

                    status = scan_result.get("status")

                    possible_readings = scan_result.get(
                        "readings",
                        [],
                    )

                    if status == "success" and possible_readings:

                        st.success("Possible meter readings detected.")

                        selected = st.selectbox(
                            "Select the correct meter reading",
                            options=range(len(possible_readings)),
                            format_func=lambda i: (
                                f"{possible_readings[i]['reading']:,.2f} kWh"
                                f" — OCR confidence: "
                                f"{possible_readings[i]['confidence']:.1%}"
                            ),
                            key="meter_candidate",
                            on_change=reset_confirmation,
                        )

                        detected_reading = possible_readings[selected]["reading"]

                        scan_completed = True

                        if st.session_state.get("meter_last_candidate") != selected:

                            st.session_state["meter_last_candidate"] = selected

                            st.session_state["meter_current_reading"] = float(
                                detected_reading
                            )

                            st.session_state["meter_confirmed"] = False

                        st.warning(
                            "Compare the detected reading "
                            "with the actual meter display. "
                            "Correct it below if necessary."
                        )

                    elif status == "crop_required":

                        st.warning(
                            "The meter display could not be "
                            "located automatically. Select "
                            "Manual Crop and isolate the display."
                        )

                    elif status == "low_confidence":

                        st.warning(
                            "The meter reading could not be "
                            "recognized with sufficient confidence. "
                            "Adjust the crop, upload a clearer "
                            "photograph or enter the reading manually."
                        )

                    else:

                        st.info(
                            scan_result.get(
                                "message",
                                "Please enter the reading manually.",
                            )
                        )

                    # Optional OCR diagnostic information

                    raw_results = scan_result.get(
                        "raw_results",
                        [],
                    )

                    if raw_results:

                        with st.expander("View OCR Detection Details"):

                            for result in raw_results:

                                st.write(
                                    f"Detected reading: "
                                    f"{result['text']} | "
                                    f"Confidence: "
                                    f"{result['confidence']:.1%} | "
                                    f"Method: "
                                    f"{result.get('processing_method', 'OCR')}"
                                )

            else:

                # Guided manual reading for analogue dial meters

                with st.expander(
                    "How to read an analogue dial meter",
                    expanded=True,
                ):

                    st.markdown("""
1. Read the dials from left to right.
2. Check the numbering direction of each dial.
3. If a pointer is between two numbers, record the number it has just passed.
4. If a pointer is between 9 and 0, record 9.
5. If a pointer appears directly on a number, check the dial to its right to determine whether it has completed its rotation.
6. Combine the digits to obtain the cumulative meter reading in kWh.
                        """)

                st.info(
                    "Enter the reading obtained from "
                    "the meter dials in the section below."
                )

    # Confirm meter reading

    st.divider()

    st.subheader("Confirm Meter Reading")

    reading_date = st.date_input(
        "Reading date",
        value=date.today(),
        max_value=date.today(),
        key="meter_reading_date",
        on_change=reset_confirmation,
    )

    current_reading = st.number_input(
        "Current meter reading (kWh)",
        min_value=0.0,
        value=None,
        step=0.01,
        format="%.2f",
        placeholder="Enter or verify meter reading",
        key=(
            "meter_current_reading"
            if entry_method == "Scan Meter Image"
            else "manual_meter_reading"
        ),
        on_change=reset_confirmation,
    )

    # Identify previous meter reading

    previous_reading = None

    has_previous = False

    if latest_reading:

        previous_reading = float(latest_reading["current_reading"])

        st.info(f"Previous saved meter reading: " f"{previous_reading:,.2f} kWh")

    else:

        st.info(
            "This is your first meter reading. "
            "You can enter a previous reading from "
            "your electricity bill or save this "
            "reading as your starting point."
        )

        has_previous = st.checkbox(
            "I have a previous meter reading",
            key="meter_has_previous",
            on_change=reset_confirmation,
        )

        if has_previous:

            previous_reading = st.number_input(
                "Previous meter reading (kWh)",
                min_value=0.0,
                value=None,
                step=0.01,
                format="%.2f",
                placeholder="Enter previous reading",
                key="meter_previous_reading",
                on_change=reset_confirmation,
            )

    rate = st.number_input(
        "Estimated electricity rate (JMD/kWh)",
        min_value=0.01,
        value=65.50,
        step=0.50,
        key="meter_electricity_rate",
        on_change=reset_confirmation,
    )

    consumption = None

    estimated_cost = None

    valid_reading = True

    if current_reading is None:

        st.warning("Please enter or scan a valid meter reading.")

        valid_reading = False

    elif current_reading <= 0:

        st.warning("Please enter a meter reading greater than zero.")

        valid_reading = False

    if has_previous and previous_reading is None:

        st.warning("Please enter your previous meter reading.")

        valid_reading = False

    # Calculate electricity consumption

    if previous_reading is not None and current_reading is not None and valid_reading:

        if current_reading < previous_reading:

            st.warning(
                "The current meter reading cannot be "
                "less than the previous meter reading."
            )

            valid_reading = False

        else:

            consumption = calculate_consumption(
                previous_reading,
                current_reading,
            )

            estimated_cost = estimate_energy_charge(
                consumption,
                rate,
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Period Consumption",
                f"{consumption:,.2f} kWh",
            )

            col2.metric(
                "Estimated Energy Cost",
                f"J${estimated_cost:,.2f}",
            )

    elif previous_reading is None and not has_previous:

        st.caption(
            "Consumption will be calculated when " "another meter reading is recorded."
        )

    # Validate the reading date

    if latest_reading:

        previous_date = date.fromisoformat(latest_reading["reading_date"])

        if reading_date < previous_date:

            st.warning(
                "The reading date cannot be earlier " "than your latest saved reading."
            )

            valid_reading = False

    st.caption(
        "Estimated energy costs do not include all JPS "
        "bill charges, taxes or other adjustments."
    )

    confirmed = st.checkbox(
        "I confirm that the meter reading is correct.",
        key="meter_confirmed",
    )

    # Save confirmed reading

    if st.button(
        "Save Meter Reading",
        icon=":material/save:",
        disabled=not (confirmed and valid_reading),
    ):

        if scan_completed:

            if current_reading == detected_reading:

                saved_method = "OCR-assisted"

            else:

                saved_method = "OCR-assisted (corrected)"

        else:

            saved_method = "Manual"

        reading_record = {
            "reading_date": str(reading_date),
            "meter_type": meter_type,
            "current_reading": current_reading,
            "previous_reading": previous_reading,
            "consumption_kwh": consumption,
            "rate_per_kwh": rate,
            "estimated_cost": estimated_cost,
            "entry_method": saved_method,
            "date_saved": datetime.now().isoformat(timespec="seconds"),
        }

        add_record(
            "meter_readings",
            reading_record,
        )

        st.toast(
            "Meter reading saved successfully!",
            icon=":material/check_circle:",
        )

        st.session_state["meter_saved"] = True

        st.rerun()

    # Display meter reading history

    st.divider()

    st.subheader("Meter Reading History")

    if not readings:

        st.info("No meter readings have been recorded yet.")

    else:

        table = pd.DataFrame(readings)

        if "meter_type" not in table.columns:

            table["meter_type"] = "Not specified"

        else:

            table["meter_type"] = table["meter_type"].fillna("Not specified")

        table = table[
            [
                "reading_date",
                "meter_type",
                "previous_reading",
                "current_reading",
                "consumption_kwh",
                "estimated_cost",
                "entry_method",
            ]
        ]

        table.columns = [
            "Date",
            "Meter Type",
            "Previous Reading (kWh)",
            "Current Reading (kWh)",
            "Consumption (kWh)",
            "Estimated Cost (JMD)",
            "Entry Method",
        ]

        st.dataframe(
            table,
            width="stretch",
            hide_index=True,
        )
