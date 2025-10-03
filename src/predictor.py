# src/predictor.py
import pandas as pd
from sklearn.linear_model import LinearRegression

def create_features(df, window_size=7):
    """Creates a 'sliding window' of past prices to use as features."""
    df_featured = df.copy()
    for i in range(1, window_size + 1):
        df_featured[f'price_lag_{i}'] = df_featured['Price'].shift(i)
    
    # The target is the current price
    df_featured['target'] = df_featured['Price']
    
    # Drop rows with NaN values created by the shift
    df_featured.dropna(inplace=True)
    return df_featured

def train_price_predictor(price_history_df):
    """
    Trains a simple Linear Regression model on the price history.
    It learns to predict the next day's price based on the last 7 days.
    """
    if len(price_history_df) < 10: # Need enough data to train
        return None

    # 1. Feature Engineering
    df_train = create_features(price_history_df[['Price']])
    
    feature_cols = [col for col in df_train.columns if 'price_lag' in col]
    X_train = df_train[feature_cols]
    y_train = df_train['target']
    
    # 2. Model Training
    model = LinearRegression()
    model.fit(X_train, y_train)
    
    return model

def generate_forecast(model, recent_prices, days_to_forecast=7):
    """Generates a forecast for the next N days."""
    if model is None:
        return []

    # Get the last 7 prices to start the prediction
    last_known_prices = recent_prices['Price'].tail(7).tolist()
    
    predictions = []
    
    for _ in range(days_to_forecast):
        # Use the last 7 days as input for the model
        input_features = [last_known_prices]
        
        # Predict the next day's price
        next_price = model.predict(input_features)[0]
        predictions.append(next_price)
        
        # Update the list for the next iteration: remove the oldest price and add the new prediction
        last_known_prices = last_known_prices[1:] + [next_price]
        
    return predictions