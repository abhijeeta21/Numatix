import time
import csv
import pandas as pd
from binance.client import Client
from strategy import NumatixStrategy

# --- CONFIGURATION ---
API_KEY = 'YOUR_TESTNET_API_KEY'        # <--- PASTE YOUR KEY HERE
API_SECRET = 'YOUR_TESTNET_SECRET_KEY'  # <--- PASTE YOUR SECRET HERE
SYMBOL = 'BTCUSDT'
# ---------------------

def get_data(client):
    """Fetch 15m and 1H data from Binance"""
    # 15 Minute Data
    k_15m = client.get_klines(symbol=SYMBOL, interval=Client.KLINE_INTERVAL_15MINUTE, limit=100)
    df_15m = pd.DataFrame(k_15m, columns=['Time','Open','High','Low','Close','Vol','a','b','c','d','e','f'])
    df_15m['Close'] = df_15m['Close'].astype(float)
    
    # 1 Hour Data
    k_1h = client.get_klines(symbol=SYMBOL, interval=Client.KLINE_INTERVAL_1HOUR, limit=100)
    df_1h = pd.DataFrame(k_1h, columns=['Time','Open','High','Low','Close','Vol','a','b','c','d','e','f'])
    df_1h['Close'] = df_1h['Close'].astype(float)
    
    return df_15m, df_1h

def log_trade(action, price):
    """Log to CSV as required"""
    timestamp = pd.Timestamp.now()
    with open('live_trades.csv', 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, SYMBOL, action, price])
    print(f"Logged {action} at {price}")

def run_live_bot():
    print(f"Starting Live Trading on {SYMBOL} (Testnet)...")
    
    # Connect to Binance Testnet
    client = Client(API_KEY, API_SECRET, testnet=True)
    strategy = NumatixStrategy()
    
    # Initialize CSV with headers if it doesn't exist
    try:
        with open('live_trades.csv', 'x', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Timestamp', 'Symbol', 'Direction', 'Price'])
    except FileExistsError:
        pass

    while True:
        try:
            print("Fetching market data...")
            df_15m, df_1h = get_data(client)
            
            # Apply Shared Strategy Logic
            df_15m, df_1h = strategy.process_data(df_15m, df_1h)
            
            # Get latest complete candle
            row_15m = df_15m.iloc[-1]
            row_1h = df_1h.iloc[-1]
            
            signal = strategy.check_signal(row_15m, row_1h)
            
            current_price = row_15m['Close']
            print(f"Price: {current_price} | Signal: {signal}")

            # Execution Logic
            if signal == 'BUY':
                # Place Order (Code commented out for safety, uncomment to trade)
                # order = client.create_order(symbol=SYMBOL, side='BUY', type='MARKET', quantity=0.001)
                print(">>> BUY EXECUTED")
                log_trade('BUY', current_price)
                
            elif signal == 'SELL':
                # order = client.create_order(symbol=SYMBOL, side='SELL', type='MARKET', quantity=0.001)
                print(">>> SELL EXECUTED")
                log_trade('SELL', current_price)

            # Wait for next check (15 seconds)
            time.sleep(15)

        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    run_live_bot()