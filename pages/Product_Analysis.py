# pages/Product_Analysis.py
import streamlit as st
import pandas as pd
from src import logic, message_generator, predictor
from streamlit.components.v1 import html
from datetime import timedelta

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
    st.sidebar.header("⚙️ Controls")
    product_names = main_df['ProductName'].unique().tolist()
    selected_product = st.sidebar.selectbox("Select a Product", sorted(product_names))
    history_df = main_df[main_df['ProductName'] == selected_product].copy()

    if not history_df.empty:
        min_date, max_date = history_df['Date'].min().date(), history_df['Date'].max().date()
        start_date, end_date = st.sidebar.slider("Select Date Range", min_value=min_date, max_value=max_date, value=(min_date, max_date), format="MMM DD, YYYY")
        
        if start_date and end_date:
            filtered_df = history_df[(history_df['Date'].dt.date >= start_date) & (history_df['Date'].dt.date <= end_date)]

            if not filtered_df.empty:
                st.header(f"Analysis for: {selected_product}")
                with st.container(border=True):
                    col1, col2, col3, col4 = st.columns(4)
                    current_price = filtered_df.sort_values(by='Date')['Price'].iloc[-1]
                    with col1: st.metric(label="Current Price", value=f"₹{current_price:,.2f}")
                    with col2: st.metric(label="Highest in Range", value=f"₹{filtered_df['Price'].max():,.2f}")
                    with col3: st.metric(label="Lowest in Range", value=f"₹{filtered_df['Price'].min():,.2f}")
                    with col4: st.metric(label="Average in Range", value=f"₹{filtered_df['Price'].mean():,.2f}")
                
                st.write("")
                tab1, tab2 = st.tabs(["📊 Price Chart & Forecast", "📋 Raw Data"])
                with tab1:
                    st.subheader("Price Over Time")
                    if st.button("🔮 Forecast Next 7 Days"):
                        with st.spinner("Training model and forecasting..."):
                            model = predictor.train_price_predictor(history_df)
                            if model:
                                forecast_values = predictor.generate_forecast(model, filtered_df)
                                last_date = filtered_df['Date'].max()
                                forecast_dates = [last_date + timedelta(days=i) for i in range(1, 8)]
                                forecast_df = pd.DataFrame({'Date': forecast_dates, 'Forecast': forecast_values}).set_index('Date')
                                plot_df = filtered_df.set_index('Date')[['Price']]
                                plot_df = pd.concat([plot_df, forecast_df], axis=1)
                                st.line_chart(plot_df)
                                st.info(f"Forecast predicts a price of approximately ₹{forecast_values[-1]:,.2f} in 7 days.")
                            else:
                                st.warning("Not enough historical data to generate a reliable forecast.")
                    else:
                        st.line_chart(filtered_df.set_index('Date')['Price'])
                with tab2:
                    st.subheader("Historical Data")
                    st.dataframe(filtered_df)

                st.markdown("---")
                with st.container(border=True):
                    st.header("🤖 Negotiation Assistant")
                    analysis = logic.analyze_opportunity(history_df)
                    st.info(analysis.get("reason"))
                    if analysis.get("opportunity"):
                        if "negotiation_messages" not in st.session_state or st.session_state.product != selected_product:
                            st.session_state.product = selected_product
                            st.session_state.negotiation_messages = []
                        if not st.session_state.negotiation_messages:
                            with st.spinner("Assistant is preparing..."):
                                initial_message = message_generator.get_chat_response(history=[], product_name=selected_product, current_price=analysis["current_price"], suggested_price=analysis["suggested_price"])
                                st.session_state.negotiation_messages.append({"role": "assistant", "content": initial_message})
                        for message in st.session_state.negotiation_messages:
                            with st.chat_message(message["role"]):
                                st.markdown(message["content"])
                        if prompt := st.chat_input("What did the seller say?"):
                            st.session_state.negotiation_messages.append({"role": "user", "content": prompt})
                            with st.chat_message("user"): st.markdown(prompt)
                            with st.chat_message("assistant"):
                                with st.spinner("Thinking..."):
                                    response = message_generator.get_chat_response(history=st.session_state.negotiation_messages, product_name=selected_product, current_price=analysis["current_price"], suggested_price=analysis["suggested_price"])
                                    st.markdown(response)
                            st.session_state.negotiation_messages.append({"role": "assistant", "content": response})
                            scroll_to_bottom()
                    else:
                        st.warning("The price is currently favorable. No negotiation is recommended at this time.")
            else:
                st.warning("No data available for the selected date range.")
else:
    st.error("Fatal Error: Could not find 'price_data_large.csv'.")