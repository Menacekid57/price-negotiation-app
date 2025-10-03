# app.py (Main landing page)
import streamlit as st

st.set_page_config(
    page_title="Price Negotiation Pro",
    page_icon="🚀",
    layout="centered"
)

st.title("Welcome to Price Negotiation Pro 🚀")
st.markdown("Your AI-powered assistant for tracking prices and finding the perfect time to buy.")
st.markdown("---")

st.header("Select an analysis tool from the sidebar to get started:")

# Updated file paths to be simpler
st.page_link("pages/Product_Analysis.py", label="Product Analysis Dashboard", icon="📈")
st.page_link("pages/Location_Analysis.py", label="Location Price Comparison", icon="🗺️")