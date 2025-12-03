import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import akshare as ak
from datetime import datetime, timedelta

# Get Shanghai Composite Index data
def get_data():
    """Fetch Shanghai Composite Index historical data using akshare"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=400)  # Get a bit more to ensure 365 days
    
    print(f"Fetching Shanghai Composite Index data from {start_date.date()} to {end_date.date()}...")
    
    try:
        # Fetch Shanghai Composite Index data using akshare
        # sh000001 is the code for Shanghai Composite Index
        data = ak.stock_zh_index_daily(symbol="sh000001")
        
        # Rename columns to standard OHLCV format (capitalize first letter)
        data.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        
        # Convert date column to datetime
        data['Date'] = pd.to_datetime(data['Date'])
        data.set_index('Date', inplace=True)
        
        # Filter data for the last year
        data = data[data.index >= start_date]
        
        print(f"Successfully fetched {len(data)} days of real Shanghai Composite Index data")
        
        return data
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        raise

# Calculate moving averages
def calculate_moving_averages(data, short_window=5, long_window=20):
    """Calculate short and long moving averages"""
    data['MA_Short'] = data['Close'].rolling(window=short_window).mean()
    data['MA_Long'] = data['Close'].rolling(window=long_window).mean()
    return data

# Generate signals based on dual moving average crossover
def generate_signals(data):
    """Generate trading signals"""
    data['Signal'] = 0
    data.loc[data['MA_Short'] > data['MA_Long'], 'Signal'] = 1  # Bullish
    data.loc[data['MA_Short'] <= data['MA_Long'], 'Signal'] = -1  # Bearish
    return data

# Predict next week
def predict_next_week(data, days=7):
    """Simple prediction based on moving average trend"""
    last_close = data['Close'].iloc[-1]
    last_ma_short = data['MA_Short'].iloc[-1]
    last_ma_long = data['MA_Long'].iloc[-1]
    last_signal = data['Signal'].iloc[-1]
    
    # Calculate trend slope from recent data
    recent_prices = data['Close'].iloc[-20:]
    trend = np.polyfit(range(len(recent_prices)), recent_prices.values, 1)[0]
    
    # Generate predictions
    predictions = []
    last_date = data.index[-1]
    
    for i in range(1, days + 1):
        # Simple prediction: last price + trend * days with some dampening
        predicted_price = last_close + trend * i * 0.8
        pred_date = last_date + timedelta(days=i)
        predictions.append({
            'Date': pred_date,
            'Predicted_Close': predicted_price
        })
    
    pred_df = pd.DataFrame(predictions)
    pred_df.set_index('Date', inplace=True)
    
    return pred_df

# Visualize results
def visualize_results(data, predictions):
    """Create visualization"""
    plt.figure(figsize=(14, 8))
    
    # Plot 1: Price and Moving Averages
    plt.subplot(2, 1, 1)
    plt.plot(data.index, data['Close'], label='Close Price', linewidth=2)
    plt.plot(data.index, data['MA_Short'], label='MA Short (5-day)', alpha=0.7)
    plt.plot(data.index, data['MA_Long'], label='MA Long (20-day)', alpha=0.7)
    
    # Plot predictions
    plt.plot(predictions.index, predictions['Predicted_Close'], 
             'r--', label='Predictions (Next 7 days)', linewidth=2, marker='o')
    
    plt.title('Shanghai Composite Index - Dual Moving Average Model', fontsize=14, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Price', fontsize=12)
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Trading Signals
    plt.subplot(2, 1, 2)
    plt.plot(data.index, data['Signal'], label='Signal (1=Bullish, -1=Bearish)', 
             linewidth=2, color='purple')
    plt.fill_between(data.index, data['Signal'], alpha=0.3)
    plt.title('Trading Signals', fontsize=14, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Signal', fontsize=12)
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('shanghai_index_prediction.png', dpi=150, bbox_inches='tight')
    print("Chart saved as 'shanghai_index_prediction.png'")
    plt.show()

# Print summary
def print_summary(data, predictions):
    """Print prediction summary"""
    print("\n" + "="*60)
    print("SHANGHAI COMPOSITE INDEX PREDICTION SUMMARY")
    print("="*60)
    print(f"\nLast trading day: {data.index[-1].date()}")
    print(f"Last close price: {data['Close'].iloc[-1]:.2f}")
    print(f"Short MA (5-day): {data['MA_Short'].iloc[-1]:.2f}")
    print(f"Long MA (20-day): {data['MA_Long'].iloc[-1]:.2f}")
    print(f"Current signal: {'BULLISH' if data['Signal'].iloc[-1] > 0 else 'BEARISH'}")
    
    print("\n" + "-"*60)
    print("PREDICTIONS FOR NEXT 7 DAYS:")
    print("-"*60)
    for date, row in predictions.iterrows():
        change = row['Predicted_Close'] - data['Close'].iloc[-1]
        change_pct = (change / data['Close'].iloc[-1]) * 100
        print(f"{date.date()}: {row['Predicted_Close']:.2f} "
              f"(Change: {change:+.2f}, {change_pct:+.2f}%)")
    print("="*60 + "\n")

# Main execution
def main():
    print("Starting Shanghai Composite Index Prediction Model...")
    print("Using Dual Moving Average Strategy\n")
    
    # Get data
    data = get_data()
    
    # Calculate moving averages
    data = calculate_moving_averages(data, short_window=5, long_window=20)
    
    # Generate signals
    data = generate_signals(data)
    
    # Remove NaN values
    data = data.dropna()
    
    # Predict next week
    predictions = predict_next_week(data, days=7)
    
    # Print summary
    print_summary(data, predictions)
    
    # Visualize
    visualize_results(data, predictions)

if __name__ == "__main__":
    main()

