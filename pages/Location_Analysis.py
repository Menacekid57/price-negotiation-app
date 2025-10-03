# pages/Location_Analysis.py
import streamlit as st
import pandas as pd
from src import message_generator

st.set_page_config(layout="wide", page_title="Location Analysis")
st.title("🗺️ Location Price Comparison")
st.markdown("Compare average prices for a product across different cities.")

@st.cache_data
def load_data(csv_path):
    try:
        df = pd.read_csv(csv_path, comment='#')
        return df
    except FileNotFoundError:
        st.error(f"Error: Could not find '{csv_path}'.")
        return None

main_df = load_data("price_data_large.csv")

if main_df is not None:
    # --- Sidebar Controls ---
    st.sidebar.header("⚙️ Controls")
    product_names = main_df['ProductName'].unique().tolist()
    selected_product = st.sidebar.selectbox("Select a Product", sorted(product_names), key="location_product_select")
    
    cities = main_df['Location'].unique().tolist()
    selected_cities = st.sidebar.multiselect("Select Cities to Compare", sorted(cities), default=cities[:5], key="location_city_select")

    if selected_product and selected_cities:
        # Filter data based on selections
        filtered_df = main_df[
            (main_df['ProductName'] == selected_product) &
            (main_df['Location'].isin(selected_cities))
        ].copy()

        if not filtered_df.empty:
            st.header(f"Comparing Prices for '{selected_product}'")
            
            # --- Bar Chart for Price Comparison ---
            st.subheader("Average Price by City")
            avg_prices = filtered_df.groupby('Location')['Price'].mean().sort_values()
            st.bar_chart(avg_prices)
            if len(avg_prices) > 1:
                st.markdown(f"**Insight:** Based on the historical average, the price is lowest in **{avg_prices.index[0]}** and highest in **{avg_prices.index[-1]}**.")

            # --- Data Table ---
            st.subheader("Raw Data for Selected Locations")
            st.dataframe(filtered_df)
            
            # --- DATA ANALYSIS CHATBOT ---
            st.markdown("---")
            st.header("💬 Ask About This Data")
            
            # Initialize a separate chat history for this page
            if "location_messages" not in st.session_state:
                st.session_state.location_messages = []

            # Display past messages
            for message in st.session_state.location_messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            # Chat input for the user
            if prompt := st.chat_input("Ask a question about the data above..."):
                # Add user message to history
                st.session_state.location_messages.append({"role": "user", "content": prompt})
                with st.chat_message("user"):
                    st.markdown(prompt)

                # Get and display assistant's response
                with st.chat_message("assistant"):
                    with st.spinner("Analyzing..."):
                        # Convert the filtered data to a string to pass to the AI
                        data_string = filtered_df.to_csv(index=False)
                        response = message_generator.get_data_query_response(prompt, data_string)
                        st.markdown(response)
                st.session_state.location_messages.append({"role": "assistant", "content": response})

        else:
            st.warning("No data available for the selected product and cities.")
    else:
        st.info("Please select a product and at least one city to begin analysis.")