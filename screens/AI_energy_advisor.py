import streamlit as st
import requests
from ai.ai_functions import (
    calculate_energy,
    generate_tips,
    ask_ai
)

def show_ai_energy_advisor():
    st.title("AI Household Energy Advisor")
    st.write("Here you can get personalized energy-saving tips, ask questions and explore ways to reduce your JPS electricity bill."
    )

    appliances = st.session_state.appliances
    if len(appliances) == 0: #ensures that appliances are present
        st.warning("Please add some appliances first.")
        return
    data, daily, monthly = calculate_energy(appliances) #calculate energy usage

    col1, col2 = st.columns(2)
    col1.metric("Daily Usage",f"{daily:.2f} kWh")

    col2.metric("Monthly Usage",f"{monthly:.2f} kWh")
    st.divider()

    tab1, tab2, tab3 = st.tabs([ #creates screen where only one visible at a time
        "My 10 Tips",
        "Ask AI",
        "What-If"
    ])

    # --------------------------------
    # TAB 1: MY 10 TIPS
    # --------------------------------
    with tab1:

        st.subheader("Your Personalized Energy-Saving Tips")
        tips = generate_tips(data)
        if not tips:
            st.info("No energy-saving recommendations available.")
        for number, tip in enumerate(tips, 1):
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(
                        f"### {number}. {tip['appliance']}"
                    )

                with col2:
                    if tip["priority"] == "High":
                        st.error("High Priority")
                    elif tip["priority"] == "Medium":
                        st.warning("Medium Priority")
                    elif tip["priority"] == "Low":
                        st.info("Low Priority")
                    else:
                        st.success("General Tip")

                st.write(tip["reason"])

                st.markdown(
                    f"**Recommendation:** {tip['tip']}"
                )

                if tip["appliance"] != "General":

                    st.caption(
                        f"Daily consumption: "
                        f"{tip['daily_kwh']:.2f} kWh"
                    )

    # --------------------------------
    # TAB 2: ASK AI
    # --------------------------------

    with tab2:
        st.subheader("Ask Your AI Energy Advisor")
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = [] #list for chat history
        col1,col2=st.columns([4,1])
        with col2:
            if st.button("Clear Chat Session"): #clear chat history
                st.session_state.chat_history=[]
                st.rerun()

        for chat in st.session_state.chat_history:
            with st.chat_message(chat["role"]):
                st.write(chat["content"])

        question = st.chat_input(
            "Ask a question about your electricity usage..."
        )
        if question:
            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })
            with st.chat_message("user"):
                st.write(question)

            with st.chat_message("assistant"):  #chat bubble for AI assistant
                with st.spinner("Thinking..."): #display loading animation
                    try: #prevent streamlit crash if ollama not working
                        answer = ask_ai(
                            question,
                            data,
                            daily,
                            monthly
                        )
                        st.write(answer)
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })
                    except requests.exceptions.RequestException as error: #catches any ollama errors
                        st.error(f"Could not connect to Ollama: {error} ")
                    except Exception as error: #catches errors inside ask_AI or any python bugs
                        st.error(f"Something went wrong: {error}") #display exact error

    # --------------------------------
    # TAB 3: WHAT-IF SIMULATOR
    # --------------------------------
    with tab3:
        st.subheader("What-If Energy Simulator")
        selected = st.selectbox(
            "Select an appliance",
            range(len(appliances)),
            format_func=lambda i: appliances[i]["name"] #matches i to name of appliance
        )
        appliance = appliances[selected]
        original_hours = float(appliance["hours"])

        new_hours = st.slider(
            "Change daily operating hours",
            min_value=0.0,
            max_value=original_hours,
            value=original_hours,
            step=0.5
        )

        power = float(appliance["kilowatts per hour"])
        quantity = int(appliance["quantity"])

        original_daily=daily

        daily_saving = (quantity * power *(original_hours - new_hours))
        monthly_saving = daily_saving * 30

        new_daily=original_daily - daily_saving
        new_monthly=new_daily * 30

        rate = 55.50 #jps estimate rate
        saving_amount = monthly_saving * rate

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Daily Energy Saved",
            f"{daily_saving:.2f} kWh"
        )
        col2.metric(
            "Monthly Energy Saved",
            f"{monthly_saving:.2f} kWh"
        )
        col3.metric(
            "Estimated Dollar Savings",
            f"${saving_amount:,.2f}"
        )
        st.divider()
        st.subheader("Comparison of Household Consumption")
        co1,co2= st.columns(2)

        co1.metric("Original Daily Usage", f"{original_daily:.2f} kWh")
        co2.metric("New Daily Usage",f"{new_daily:.2f} kWh",
                   delta=f"-{daily_saving:.2f} kWh", #minus sign creates downward arrow
                   delta_color="inverse") #negative numbers red by default this changes it
        
        st.write(
            f"You changed your {appliance['name']} "
            f"from {original_hours} hours to "
            f"{new_hours} hours per day."
        )
        st.write(
            f"Your household could save around "
            f"**{monthly_saving:.2f} kWh per month**."
        )