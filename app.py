# app.py
import streamlit as st
import base64

@st.cache_data
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_png_as_page_bg(png_file):
    bin_str = get_base64_of_bin_file(png_file)
    page_bg_img = f'''
    <style>
    /* Main app container */
    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    /* Overlay for readability */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-color: rgba(0, 0, 0, 0.6); /* Adjust opacity here */
        z-index: -2;
    }}
    /* Make header and sidebar transparent */
    [data-testid="stHeader"], [data-testid="stSidebar"] {{
        background-color: transparent;
    }}
    /* Ensure the main content area is also transparent */
    .main {{
        background-color: transparent;
    }}
    /* Adjust specific containers to avoid white backgrounds */
    [data-testid="stHorizontalBlock"] {{
        background-color: transparent;
    }}

    /* You can add more targeted styles here later for the "floating" effect */
    /* For example, for text blocks: */
    h1, h2, h3, h4, h5, h6, .stMarkdown, .stText {{
        padding: 10px 15px; /* Add some padding around text */
        background-color: rgba(255, 255, 255, 0.05); /* Very light, subtle background */
        border-radius: 8px; /* Rounded corners */
        backdrop-filter: blur(5px); /* Frosted glass effect */
        margin-bottom: 10px; /* Space below blocks */
        border: 1px solid rgba(255, 255, 255, 0.1); /* Subtle border */
    }}

    /* Specific styles for buttons and inputs will be in .streamlit/config.toml */

    </style>
    '''
    st.markdown(page_bg_img, unsafe_allow_html=True)

st.set_page_config(
    page_title="Price Negotiation Pro",
    page_icon="🚀",
    layout="centered",
    initial_sidebar_state="expanded" # Keep sidebar expanded
)

# --- CALL THE FUNCTION AT THE TOP ---
try:
    set_png_as_page_bg('background.png')
except FileNotFoundError:
    st.warning("background.png not found. Please add a background image to your project folder.")

# Your app content
st.title("Welcome to Price Negotiation Pro 🚀")
st.markdown("Your AI-powered assistant for tracking prices and finding the perfect time to buy.")
st.markdown("---")

st.header("Select an analysis tool from the sidebar to get started:")
st.page_link("pages/Product_Analysis.py", label="Product Analysis Dashboard", icon="📈")
st.page_link("pages/Location_Analysis.py", label="Location Price Comparison", icon="🗺️")