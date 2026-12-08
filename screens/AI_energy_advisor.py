import streamlit as st
import ollama
from services.storage import get_records

from ai.ai_functions import calculate_energy, generate_tips, ask_ai
from utils.page_styles import (
    apply_page_style,
    page_header,
    page_container,
)


def show_ai_energy_advisor():

    apply_page_style("advisor.png")

    page_header(
        "AI Energy Advisor",
        "Your intelligent assistant for managing electricity "
        "consumption, reducing energy costs and making "
        "smarter household energy decisions.",
    )

    with page_container():
        show_advisor_content()


def show_advisor_content():

    # Ask AI questions without registering appliances first
    appliances = st.session_state.get("appliances", [])

    data, daily, monthly = calculate_energy(appliances)  # calculate energy usage

    col1, col2 = st.columns(2)
    col1.metric("Estimated Daily Usage", f"{daily:.2f} kWh")

    col2.metric("Estimated Monthly Usage", f"{monthly:.2f} kWh")
    st.divider()

    tab1, tab2, tab3 = st.tabs(
        [  # creates screen where only one visible at a time
            "My 10 Tips",
            "Ask AI",
            "What-If",
        ]
    )

    # --------------------------------
    # TAB 1: MY 10 TIPS
    # --------------------------------
    with tab1:
        st.subheader("Your 10 Energy-Saving Tips")
        tips = generate_tips(data)

        for number, tip in enumerate(
            tips, 1
        ):  # enumerate-auto counter for tips starting at 1
            st.write(
                f"**{number}. {tip['appliance']}"
                f"({tip['percentage']:.1f}% of usage)**"
            )  # "**text**"-makes text bold
            st.write(tip["tip"])

    # --------------------------------
    # TAB 2: ASK AI
    # --------------------------------

    with tab2:
        st.subheader("Ask Your AI Energy Advisor")
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []  # list for chat history
        col1, col2 = st.columns([4, 1])
        with col2:
            if st.button("Clear Chat Session"):  # clear chat history
                st.session_state.chat_history = []
                st.rerun()

        for chat in st.session_state.chat_history:
            with st.chat_message(chat["role"]):
                st.write(chat["content"])

        question = st.chat_input("Ask a question about your electricity usage...")
        if question:
            st.session_state.chat_history.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):  # chat bubble for AI assistant
                with st.spinner("Thinking..."):  # display loading animation
                    try:  # prevent streamlit crash if ollama not working
                        answer = st.write_stream(
                            ask_ai(
                                question,
                                data,
                                daily,
                                monthly,
                                st.session_state.chat_history[:-1],
                            )
                        )
                        st.session_state.chat_history.append(
                            {"role": "assistant", "content": answer}
                        )
                    except ollama.ResponseError as error:  # catches any ollama errors
                        st.error(f"Ollama error: {error} ")
                    except ConnectionError:
                        st.error(
                            "Could not connect to Ollama. "  # catches errors inside ask_AI or any python bugs
                            "Please ensure Ollama is running. "
                        )
                    except Exception as error:
                        st.error(
                            f"Something went wrong: {error}"
                        )  # display exact error

    # --------------------------------
    # TAB 3: WHAT-IF SIMULATOR
    # --------------------------------
    with tab3:
        st.subheader("What-If Energy Simulator")
        if not appliances:
            st.info("Register an appliance to use the simulator")
        else:
            selected = st.selectbox(
                "Select an appliance",
                range(len(appliances)),
                format_func=lambda i: appliances[i][
                    "name"
                ],  # matches i to name of appliance
            )
            appliance = appliances[selected]
            original_hours = float(appliance["hours"])

            # ADDED FOR CHECKS!
            st.write("Selected appliance:", appliance["name"])
            st.write("Registered hours:", original_hours)
            st.write("Slider minimum:", 0.0)
            st.write("Slider maximum:", original_hours)

            new_hours = st.slider(
                "Change daily operating hours",
                min_value=0.0,
                max_value=float(original_hours),
                value=float(original_hours),
                step=0.5,
                format="%.1f",
                key=f"what_if_hours_{selected}",
            )

            # ADD FOR CHECKS!
            st.write("Selected slider hours:", new_hours)

            # supports both the old and new dictionary keys

            power = float(
                appliance.get("kilowatts") or appliance.get("kilowatts per hour")
            )

            quantity = int(appliance["quantity"])

            original_daily = daily

            daily_saving = quantity * power * (original_hours - new_hours)
            monthly_saving = daily_saving * 30

            new_daily = original_daily - daily_saving
            new_monthly = new_daily * 30

            rate = st.number_input(
                "Estimated electricity rate (JMD/kwh)",
                min_value=0.01,
                value=55.50,
                step=0.50,
                key="ai_simulator_rate",
            )  # jps estimate rate
            #   users can test different electricity rates rather than relying on the hardcoded rate.

            saving_amount = monthly_saving * rate

            col1, col2, col3 = st.columns(3)

            col1.metric("Daily Energy Saved", f"{daily_saving:.2f} kWh")
            col2.metric("Monthly Energy Saved", f"{monthly_saving:.2f} kWh")
            col3.metric("Estimated Dollar Savings", f"${saving_amount:,.2f}")
            st.divider()
            st.subheader("Comparison of Household Consumption")
            co1, co2 = st.columns(2)

            co1.metric("Original Daily Usage", f"{original_daily:.2f} kWh")
            co2.metric(
                "New Daily Usage",
                f"{new_daily:.2f} kWh",
                delta=f"-{daily_saving:.2f} kWh",  # minus sign creates downward arrow
                delta_color="inverse",
            )  # negative numbers red by default this changes it

            st.write(
                f"You changed your {appliance['name']} "
                f"from {original_hours} hours to "
                f"{new_hours} hours per day."
            )
            st.write(
                f"Your household could save around "
                f"**{monthly_saving:.2f} kWh per month**."
            )
