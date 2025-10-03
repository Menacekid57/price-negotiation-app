# pages/Product_Analysis.py
import streamlit as st
import pandas as pd
from src import logic, message_generator
from streamlit.components.v1 import html

# --- Auto-scrolling Function ---
def scroll_to_bottom():
    js = """
    <script>
        function scroll() {
            const messages = window.parent.document.querySelectorAll('[data-testid="stChatMessage"]');
            if (messages.length > 0) {
                messages[messages.length - 1].scrollIntoView({ behavior: 'smooth', block: 'end' });
            }
        }
        setTimeout(scroll, 200);
    </script>
    """
    html(js, height=0)

st.set_page_config(layout="wide", page_title="Product Analysis")
st.title("📈 Product Analysis Dashboard")

@st.cache_data
def load_data(csv_path):
    try:
        df = pd.read_csv(csv_path, comment='#')
        df['Date'] = pd.to_datetime(df['Date'])
        return df
    except FileNotFoundError:
        return None

main_df = load_data("price_data_large.csv")

if main_df is not None:
    # --- Sidebar ---
    st.sidebar.header("⚙️ Controls")
    product_names = main_df['ProductName'].unique().tolist()
    selected_product = st.sidebar.selectbox("Select a Product", sorted(product_names))

    history_df = main_df[main_df['ProductName'] == selected_product].copy()

    if not history_df.empty:
        min_date = history_df['Date'].min().date()
        max_date = history_df['Date'].max().date()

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
                st.header(f"Analysis for: {selected_product}")
                
                # --- Key Metrics, Chart, and Table (Unchanged) ---
                with st.container(border=True):
                    # ... (Metric card code)
                    col1, col2, col3, col4 = st.columns(4)
                    current_price = filtered_df.sort_values(by='Date')['Price'].iloc[-1]
                    with col1: st.metric(label="Current Price", value=f"₹{current_price:,.2f}")
                    with col2: st.metric(label="Highest in Range", value=f"₹{filtered_df['Price'].max():,.2f}")
                    with col3: st.metric(label="Lowest in Range", value=f"₹{filtered_df['Price'].min():,.2f}")
                    with col4: st.metric(label="Average in Range", value=f"₹{filtered_df['Price'].mean():,.2f}")
                st.write("") 
                tab1, tab2 = st.tabs(["📊 Price Chart", "📋 Raw Data"])
                with tab1:
                    st.subheader("Price Over Time")
                    st.line_chart(filtered_df.set_index('Date')['Price'])
                with tab2:
                    st.subheader("Historical Data")
                    st.dataframe(filtered_df)

                # --- Negotiation Chatbot (NEW, MORE ROBUST LOGIC) ---
                st.markdown("---")
                with st.container(border=True):
                    st.header("🤖 Negotiation Assistant")
                    analysis = logic.analyze_opportunity(history_df)
                    st.info(analysis.get("reason"))

                    if analysis.get("opportunity"):
                        # Initialize or reset chat history when the product changes
                        if "negotiation_messages" not in st.session_state or st.session_state.product != selected_product:
                            st.session_state.product = selected_product
                            st.session_state.negotiation_messages = []

                        # Generate the initial message only if the chat is empty
                        if not st.session_state.negotiation_messages:
                            with st.spinner("Assistant is preparing..."):
                                initial_message = message_generator.get_chat_response(
                                    history=[], product_name=selected_product,
                                    current_price=analysis["current_price"],
                                    suggested_price=analysis["suggested_price"]
                                )
                                st.session_state.negotiation_messages.append({"role": "assistant", "content": initial_message})

                        # Display all past messages
                        for message in st.session_state.negotiation_messages:
                            with st.chat_message(message["role"]):
                                st.markdown(message["content"])

                        # Chat input for user
                        if prompt := st.chat_input("What did the seller say?"):
                            st.session_state.negotiation_messages.append({"role": "user", "content": prompt})
                            with st.chat_message("user"): st.markdown(prompt)
                            
                            with st.chat_message("assistant"):
                                with st.spinner("Thinking..."):
                                    response = message_generator.get_chat_response(
                                        history=st.session_state.negotiation_messages, product_name=selected_product,
                                        current_price=analysis["current_price"],
                                        suggested_price=analysis["suggested_price"]
                                    )
                                    st.markdown(response)
                            st.session_state.negotiation_messages.append({"role": "assistant", "content": response})
                            scroll_to_bottom()
                    else:
                        st.warning("The price is currently favorable. No negotiation is recommended at this time.")
            else:
                st.warning("No data available for the selected date range.")
else:
    st.error("Fatal Error: Could not find 'price_data_large.csv'.")