import streamlit as st
import base64

from pathlib import Path
from html import escape

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"


# Convert background image to Base64
@st.cache_data
def encode_image(image_path):
    with open(image_path, "rb") as image:
        return base64.b64encode(image.read()).decode()


# Apply reusable page styling
def apply_page_style(background_image=None):

    background = """
        linear-gradient(
            135deg,
            #FFF3E0 0%,
            #FFE0B2 50%,
            #FFCC80 100%
        )
    """

    if background_image:

        image_path = ASSETS_DIR / background_image

        if image_path.exists():

            encoded_image = encode_image(str(image_path))

            image_type = "png" if image_path.suffix.lower() == ".png" else "jpeg"

            background = f"""
                linear-gradient(
                    rgba(0, 0, 0, 0.55),
                    rgba(0, 0, 0, 0.55)
                ),
                url("data:image/{image_type};base64,{encoded_image}")
            """

    st.markdown(
        f"""
        <style>

        /* Main page background */
        [data-testid="stAppViewContainer"] {{
            background-image: {background};
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* Main content spacing */
        [data-testid="stMainBlockContainer"] {{
            padding-top: 2rem;
            padding-bottom: 2rem;
        }}

        /* Main content container */
        .st-key-page_content {{
            background-color: rgba(255, 255, 255, 0.97);
            padding: 25px;
            border-radius: 18px;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.12);
            color: #252525;
        }}

        /* Section headings and text */
        .st-key-page_content h1,
        .st-key-page_content h2,
        .st-key-page_content h3,
        .st-key-page_content p,
        .st-key-page_content label {{
            color: #252525;
        }}

        /* Metric cards */
        [data-testid="stMetric"] {{
            background-color: #FFF8EF;
            border: 1px solid #FFE0B2;
            border-radius: 12px;
            padding: 18px;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricLabel"] {{
            color: #252525;
        }}

                /* Notification and information boxes */
        .st-key-page_content [data-testid="stAlert"] {{
            background-color: #293241;
            border-radius: 10px;
            color: #FFFFFF !important;
        }}

        .st-key-page_content [data-testid="stAlert"] p,
        .st-key-page_content [data-testid="stAlert"] span,
        .st-key-page_content [data-testid="stAlert"] li,
        .st-key-page_content [data-testid="stAlert"] strong,
        .st-key-page_content [data-testid="stAlert"] div {{
            color: #FFFFFF !important;
        }}

        /* Section dividers */
        .st-key-page_content hr {{
            border: none;
            border-top: 1px solid #E0D6CC;
            margin-top: 20px;
            margin-bottom: 20px;
        }}

        /* Buttons */
        .st-key-page_content .stButton > button {{
            background-color: #252525;
            color: white;
            border: 1px solid #252525;
            border-radius: 8px;
            font-weight: 600;
        }}

        .st-key-page_content .stButton > button p {{
            color: white;
        }}

        .st-key-page_content .stButton > button:hover {{
            background-color: white;
            color: #252525;
            border: 1px solid #252525;
        }}

        .st-key-page_content .stButton > button:hover p {{
            color: #252525;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


# Create a reusable page header
def page_header(title, description):

    st.markdown(
        f"""
<div style="
    background: linear-gradient(135deg, #FF7043, #FF9800);
    padding: 25px 30px;
    border-radius: 16px;
    margin-bottom: 20px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.15);
">
<h1 style="color: white; margin: 0; font-size: 32px;">
{escape(title)}
</h1>
<p style="color: white; margin-top: 8px; margin-bottom: 0; font-size: 16px;">
{escape(description)}
</p>
</div>
        """,
        unsafe_allow_html=True,
    )


# Create the main page content container
def page_container():

    return st.container(
        key="page_content",
        border=False,
    )
