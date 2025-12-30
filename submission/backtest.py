import pandas as pd
import yfinance as yf
from backtesting import Backtest, Strategy
from strategy import NumatixStrategy

# 1. Fetch Data (Using yfinance to make it runnable immediately)
print("Fetching data...")
data_15m = yf.download("BTC-USD", interval="15m", period="60d")
data_1h = yf.download("BTC-USD", interval="1h", period="60d")

# Clean data columns for Backtesting.py
data_15m.columns = [c[0] for c in data_15m.columns]
data_1h.columns = [c[0] for c in data_1h.columns]

# Align 1H data to 15m timestamps (Forward fill trend data)
# This simulates "what was the 1H trend at this specific 15m candle"
data_1h_resampled = data_1h.reindex(data_15m.index, method='ffill')

class BacktestWrapper(Strategy):
    """
    Wrapper to connect NumatixStrategy logic to Backtesting.py framework.
    """
    def init(self):
        # Initialize the shared logic class
        self.strat_logic = NumatixStrategy()
        
        # Prepare data
        self.df_15m, self.df_1h = self.strat_logic.process_data(
            self.data.df.copy(), 
            data_1h_resampled.copy()
        )

    def next(self):
        # Get current row index
        idx = len(self.data) - 1
        
        # Get the specific rows for this timestamp
        row_15m = self.df_15m.iloc[idx]
        row_1h = self.df_1h.iloc[idx]
        
        # ASK THE SHARED CLASS FOR A SIGNAL
        signal = self.strat_logic.check_signal(row_15m, row_1h)
        
        # Execute Trade
        if signal == 'BUY' and not self.position:
            self.buy()
            
        elif signal == 'SELL' and self.position:
            self.position.close()

# Run Backtest
bt = Backtest(data_15m, BacktestWrapper, cash=10000, commission=.002)
stats = bt.run()
print(stats)

# Save trades to CSV (Requirement)
trades = stats['_trades']
trades['Timestamp'] = trades.index
trades.to_csv('backtest_trades.csv', index=False)
print("\nSaved backtest_trades.csv successfully.")