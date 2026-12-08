import streamlit as st
from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)

def show_electrical_safety():

    apply_page_style("safety.png")

    page_header(
        "Electrical Safety",
        "Protect your household with practical electrical "
        "safety guidance and preventative maintenance tips."
    )

    with page_container():
        show_safety_content()


def show_safety_content():

    st.write(
        "Saving energy goes hand-in-hand with keeping your family safe from electrical hazards:"
    )

    st.write(
        "Tip 1: Do not attempt DIY electrical fixes or wiring changes: \n "
        "Only hire licensed or registered electricians for home repairs, wiring checks, and appliance installations."
    )

    st.write(
        "Tip 2: Use Surge Protectors: \n"
        "Protect valuable electronics—such as televisions, refrigerators, computers, and "
        "sound systems with good quality surge protectors."
    )

    st.write(
        "Tip 3: Childproof Outlets and Cords: \n"
        " Cover wall outlets, keep electrical cords out of the reach of children,"
        " and teach children never to stick objects into sockets or touch exposed wires."
    )

    st.write(
        "Tip 4: Watch for Warning Signs: \n"
        "Unplug a malfunctioning appliance only if it is safe to do so. Do not touch equipment that is sparking, smoking, wet, or otherwise dangerous."
    )

    st.write(
        "Tip 5: Avoid Overlaoding Electrical Outlets\n\n"
        "Do not connect too many high-powered appliances"
        "to one socket or extensiion cord."
        "Overload circuits can overheat and cause fires."
    )

    st.write(
        "Tip 6: Keep Electricity Away from Water\n\n"
        "Never handle electrical appliances, plugs, "
        "or switches with wet hands. Keep electrical "
        "equipment away from sinks and wet areas."
    )

    st.write(
        "Tip 7: Check Electrical Cords Regularly\n\n"
        "Look for damaged insulation, exposed wires, "
        "loose plugs, or signs of overheating. "
        "Stop using damaged equipment."
    )

    st.write(
        "Tip 8: Practise Generator Safety\n\n"
        "Never operate a fuel-powered generator indoors "
        "or near doors, windows, or ventilation openings. "
        "Generators produce deadly carbon monoxide. "
        "Have a qualified electrician install any "
        "connection to household wiring."
    )

    st.write(
        "Tip 9: Stay Away from Fallen Power Lines\n\n"
        "After storms or hurricanes, never approach "
        "fallen electrical lines. Report them to "
        "the electricity provider or emergency services."
    )

    st.write(
        "Tip 10: Know When to Call an Electrician\n\n"
        "Repeated circuit-breaker trips, burning smells, "
        "electric shocks, and unusually hot outlets "
        "require professional attention."
    )

    st.divider()

    st.subheader("Electrical Safety Checklist")

    safety_checks = [
        "Electrical outlets are not overloaded",
        "Electrical cords are in good condition",
        "Appliances are kept away from water",
        "Children cannot access exposed wiring",
        "Damaged appliances are not being used",
        "Smoke alarms are tested regularly",
    ]

    for index, check in enumerate(safety_checks):
        st.checkbox(check, key=f"safety_check_{index}")

    st.info(
        "This checklist is for household awareness. "
        "It does not replace a professional "
        "electrical safety inspection."
    )
