# app.py
import streamlit as st
import pandas as pd
from src import logic, message_generator

# --- Page Configuration & Styling ---
st.set_page_config(layout="wide", page_title="Price Negotiation Pro")
st.markdown("""
    <style>
    .stMetric {
        border: 1px solid #262730;
        border-radius: 0.5rem;
        padding: 1rem;
    }
    .stTabs [data-baseweb="tab-list"] {
		gap: 24px;
	}
    </style>
    """, unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data
def load_data(csv_path):
    try:
        df = pd.read_csv(csv_path, comment='#')
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    except FileNotFoundError:
        return None

# --- Main App ---
st.title("Price Negotiation Pro 🚀")
st.markdown("Your AI-powered assistant for tracking prices and finding the perfect time to buy.")

main_df = load_data("price_data_large.csv")

if main_df is not None:
    # --- Sidebar ---
    st.sidebar.header("⚙️ Controls")
    product_names = main_df['ProductName'].unique().tolist()
    selected_product = st.sidebar.selectbox("Select a Product", sorted(product_names))
    st.sidebar.markdown("---")
    st.sidebar.info("This app helps you track historical pricing and suggests when and what to offer.")

    history_df = main_df[main_df['ProductName'] == selected_product].copy()

    if not history_df.empty:
        min_date = history_df['Date'].min().date()
        max_date = history_df['Date'].max().date()

        # --- Date Slider ---
        start_date, end_date = st.sidebar.slider(
            "Select Date Range",
            min_value=min_date, max_value=max_date,
            value=(min_date, max_date), format="MMM DD, YYYY"
        )
        
        if start_date and end_date:
            filtered_df = history_df[
                (history_df['Date'].dt.date >= start_date) & 
                (history_df['Date'].dt.date <= end_date)
            ]

            if not filtered_df.empty:
                st.header(f"📈 Analysis for: {selected_product}")
                
                # --- Key Metrics ---
                with st.container(border=True):
                    col1, col2, col3, col4 = st.columns(4)
                    current_price = filtered_df.sort_values(by='Date')['Price'].iloc[-1]
                    with col1: st.metric(label="Current Price", value=f"₹{current_price:,.2f}")
                    with col2: st.metric(label="Highest in Range", value=f"₹{filtered_df['Price'].max():,.2f}")
                    with col3: st.metric(label="Lowest in Range", value=f"₹{filtered_df['Price'].min():,.2f}")
                    with col4: st.metric(label="Average in Range", value=f"₹{filtered_df['Price'].mean():,.2f}")
                
                st.write("") 

                # --- Visualizations ---
                tab1, tab2 = st.tabs(["📊 Price Chart", "📋 Raw Data"])
                with tab1:
                    st.subheader("Price Over Time")
                    st.line_chart(filtered_df.set_index('Date')['Price'])
                with tab2:
                    st.subheader("Historical Data")
                    formatted_df = filtered_df.copy()
                    formatted_df['Price'] = formatted_df['Price'].map('₹{:,.2f}'.format)
                    st.dataframe(formatted_df)

                # --- Negotiation Chatbot ---
                st.markdown("---")
                with st.container(border=True):
                    st.header("🤖 Negotiation Assistant")
                    analysis = logic.analyze_opportunity(history_df)
                    st.info(analysis.get("reason"))

                    if analysis.get("opportunity"):
                        if "messages" not in st.session_state or st.session_state.product != selected_product:
                            st.session_state.product = selected_product
                            initial_message = message_generator.get_chat_response(
                                history=[], product_name=selected_product,
                                current_price=analysis["current_price"],
                                # --- TYPO FIXED HERE ---
                                suggested_price=analysis["suggested_price"]
                            )
                            st.session_state.messages = [{"role": "assistant", "content": initial_message}]

                        for message in st.session_state.messages:
                            with st.chat_message(message["role"]):
                                st.markdown(message["content"])

                        if prompt := st.chat_input("What did the seller say?"):
                            st.session_state.messages.append({"role": "user", "content": prompt})
                            with st.chat_message("user"): st.markdown(prompt)
                            with st.chat_message("assistant"):
                                with st.spinner("Thinking..."):
                                    response = message_generator.get_chat_response(
                                        history=st.session_state.messages, product_name=selected_product,
                                        current_price=analysis["current_price"],
                                        # --- TYPO FIXED HERE ---
                                        suggested_price=analysis["suggested_price"]
                                    )
                                    st.markdown(response)
                            st.session_state.messages.append({"role": "assistant", "content": response})
                    else:
                        st.warning("The price is currently favorable. No negotiation is recommended at this time.")
            else:
                st.warning("No data available for the selected date range.")
else:
    st.error("Fatal Error: Could not find 'price_data_large.csv'. Make sure it's in the same folder as app.py.")