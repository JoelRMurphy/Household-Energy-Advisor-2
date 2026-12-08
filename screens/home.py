import streamlit as st
from pathlib import Path
import base64

# Locate the assets folder
ASSETS = Path(__file__).resolve().parent.parent / "assets"


def show_home():

    # Load the background image
    background_path = ASSETS / "home_background1.png"

    background_css = ""

    if background_path.is_file():

        encoded_image = base64.b64encode(background_path.read_bytes()).decode()

        background_css = f"""
        [data-testid="stAppViewContainer"]:has(.st-key-home_hero) {{
            background-image:
                linear-gradient(
                    rgba(255, 255, 255, 0.20),
                    rgba(255, 255, 255, 0.20)
                ),
                url("data:image/png;base64,{encoded_image}");

            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        """

    st.markdown(f"<style>{background_css}</style>", unsafe_allow_html=True)

    # Homepage container styling
    st.markdown(
        """
        <style>

        /* Hero container */
        .st-key-home_hero {
            background:
                linear-gradient(
                    180deg,
                    rgba(255, 255, 255, 0.50) 0%,
                    rgba(255, 255, 255, 0.18) 35%,
                    rgba(255, 255, 255, 0.00) 50%
                ),
                linear-gradient(
                    135deg, #FF7043, #FF9800
                );

            padding: 30px;
            border-radius: 20px;
            margin-bottom: 20px;

            box-shadow:
                inset 0 2px 3px rgba(255, 255, 255, 0.65),
                inset 0 -3px 6px rgba(0, 0, 0, 0.10),
                0 6px 20px rgba(0, 0, 0, 0.15);
        }

        .st-key-home_hero h1 {
            color: #FFD84D !important;
        }

        .st-key-home_hero h3 {
            color: #FFFFFF !important;
        }

        /* Explanation container */
        .st-key-explanation {
            background: rgba(255,255,255,0.96);
            padding: 30px;
            border-radius: 20px;
            margin-bottom: 20px;
            box-shadow: 0 6px 20px rgba(0,0,0,0.15);
        }

        .st-key-explanation h2 {
            color: #228B22 !important;
        }

        .st-key-explanation p,
        .st-key-explanation li,
        .st-key-explanation strong {
            color: #222222 !important;
        }

        .st-key-explanation li::marker {
            color: #FF7043;
        }

                /* Navigation container */
        .st-key-navigate {
            background:
                linear-gradient(
                    180deg,
                    rgba(255, 255, 255, 0.50) 0%,
                    rgba(255, 255, 255, 0.18) 35%,
                    rgba(255, 255, 255, 0.00) 50%
                ),
                linear-gradient(
                    135deg, #FF7043, #FF9800
                );

            padding: 30px;
            border-radius: 20px;
            margin-bottom: 20px;

            box-shadow:
                inset 0 2px 3px rgba(255, 255, 255, 0.65),
                inset 0 -3px 6px rgba(0, 0, 0, 0.10),
                0 6px 20px rgba(0, 0, 0, 0.15);
        }

        .st-key-navigate h3 {
            color: #FFD84D !important;
        }

        /* Individual navigation cards */
        .st-key-home_step_1,
        .st-key-home_step_2,
        .st-key-home_step_3,
        .st-key-home_step_4 {
            background: #FFF5E9;
            padding: 18px;
            border-radius: 12px;
            min-height: 230px;
        }

        .st-key-navigate h4 {
            color: #228B22 !important;
        }

        .st-key-navigate p {
            color: #333333 !important;
        }

        /* Navigation button text before hover */
        .st-key-navigate .stButton button,
        .st-key-navigate .stButton button p {
            color: #FFFFFF !important;
            transition: color 0.2s ease,
                        background-color 0.2s ease;
        }

        /* Navigation buttons during hover */
        .st-key-navigate .stButton button:hover {
            background-color: #FFFFFF !important;
            color: #333333 !important;
        }

        .st-key-navigate .stButton button:hover p {
            color: #333333 !important;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )

    # CONTAINER 1: HERO SECTION

    with st.container(border=False, key="home_hero"):

        col1, col2 = st.columns([2, 0.8], vertical_alignment="center")

        # Text on the left
        with col1:

            st.markdown(
                """
                <h1>Smart Advisor</h1>

                <h3>
                    Tracking your electricity has
                    never been this easy.
                </h3>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Get Started",
                icon=":material/arrow_forward:",
                key="btn_get_started",
                type="primary",
            ):
                st.session_state["page_selector"] = "Appliance Manager"
                st.rerun()

        # Image on the right
        with col2:

            image_path = ASSETS / "Living Room.png"

            if image_path.is_file():
                st.image(str(image_path), width="stretch")
            else:
                st.warning("Hero image unavailable.")

    # CONTAINER 2: ABOUT SMART ADVISOR

    with st.container(border=False, key="explanation"):

        st.header("What is Smart Advisor?")

        st.markdown("""
        SmartAdvisor is a web application that helps
        people estimate appliance consumption, compare
        usage, and receive practical advice suited to
        their household.

        Many Jamaican households want to understand
        which appliances contribute most to their
        electricity use and how changes in daily
        habits might reduce their costs.
        """)

        st.header("Who is this App For?")

        st.markdown("""
        Does your household face challenges in keeping
        monthly JPS bills affordable?

        Many households receive their monthly Jamaica
        Public Service (JPS) bill without knowing which
        appliances are driving up the cost.

        **Why This App Matters:**

        - **See Where Your Money Goes:** Estimate
          electricity consumption and costs for
          individual household appliances.

        - **Monitor Your Consumption:** Register your
          appliances and visualize estimated monthly
          energy usage.

        - **Simulate Savings:** Explore how changes
          in appliance usage could reduce electricity
          consumption and costs.

        - **Get Smart Alerts and AI Advice:** Create
          energy reminders and ask the AI Advisor
          for personalized energy-saving tips.

        - **Stay Electrically Safe:** Learn practical
          ways to reduce electrical hazards around
          your household.
        """)

    # CONTAINER 3: HOW TO NAVIGATE

    with st.container(border=False, key="navigate"):

        st.subheader("How to Navigate the App")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            with st.container(key="home_step_1"):

                st.markdown("#### Step 1")

                st.markdown("**Appliance Manager**")

                st.write(
                    "Register your household appliances, "
                    "power ratings and operating hours."
                )

                if st.button(
                    "Manage Appliances", key="home_appliances", width="stretch"
                ):
                    st.session_state["page_selector"] = "Appliance Manager"
                    st.rerun()

        with c2:
            with st.container(key="home_step_2"):

                st.markdown("#### Step 2")

                st.markdown("**Energy Calculator**")

                st.write(
                    "Calculate and save estimated energy "
                    "consumption and electricity costs."
                )

                if st.button(
                    "Calculate Energy", key="home_calculator", width="stretch"
                ):
                    st.session_state["page_selector"] = "Energy Calculator"
                    st.rerun()

        with c3:
            with st.container(key="home_step_3"):

                st.markdown("#### Step 3")

                st.markdown("**Energy Dashboard**")

                st.write(
                    "Visualize consumption, compare costs "
                    "and identify potential savings."
                )

                if st.button("View Dashboard", key="home_dashboard", width="stretch"):
                    st.session_state["page_selector"] = "Energy Dashboard"
                    st.rerun()

        with c4:
            with st.container(key="home_step_4"):

                st.markdown("#### Step 4")

                st.markdown("**AI Energy Advisor**")

                st.write(
                    "Ask questions and receive personalized "
                    "energy-saving recommendations."
                )

                if st.button("Ask AI Advisor", key="home_ai", width="stretch"):
                    st.session_state["page_selector"] = "AI Energy Advisor"
                    st.rerun()
