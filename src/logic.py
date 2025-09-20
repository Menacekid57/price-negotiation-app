# src/logic.py
import pandas as pd # Make sure to import pandas

def analyze_opportunity(price_history_df):
    """Analyzes a DataFrame of price history using percentiles."""
    prices_series = price_history_df.sort_values(by='Date', ascending=False)['Price']
    prices = prices_series.tolist()

    if not prices:
        return {"opportunity": False, "reason": "No price history found."}

    current_price = prices[0]

    if len(prices) < 5: # Need a few data points for percentiles to be meaningful
        suggested_price = current_price * 0.95
        return {
            "opportunity": True,
            "reason": f"Not enough data for deep analysis. Suggesting a default 5% discount offer.",
            "current_price": current_price,
            "suggested_price": round(suggested_price, 2)
        }

    # --- NEW STATISTICAL LOGIC ---
    avg_price = prices_series.mean()
    # Calculate the 25th percentile: 25% of historical prices were at or below this value.
    p25_price = prices_series.quantile(0.25) 

    # Only suggest negotiating if the current price is above average.
    if current_price > avg_price:
        # The suggested price is now the 25th percentile, a more realistic low price.
        suggested_price = p25_price
        return {
            "opportunity": True,
            "reason": f"Current price ₹{current_price:,.2f} is above the recent average. Aiming for the bottom 25% of historical prices.",
            "current_price": current_price,
            "suggested_price": round(suggested_price, 2)
        }
    
    return {"opportunity": False, "reason": f"Current price ₹{current_price:,.2f} is at or below the recent average."}