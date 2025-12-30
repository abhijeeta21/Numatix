import pandas_ta as ta

class NumatixStrategy:
    """
    Shared strategy logic for Numatix Assignment.
    
    Strategy: Multi-Timeframe Trend Following
    1. Filter (1H): Price > EMA(50) -> BULLISH Trend
    2. Entry (15m): SMA(10) crosses above SMA(20)
    3. Exit: SMA(10) crosses below SMA(20)
    """
    def __init__(self, fast_period=10, slow_period=20, trend_period=50):
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.trend_period = trend_period

    def process_data(self, df_15m, df_1h):
        """
        Calculates indicators for both timeframes.
        """
        # 1. Calculate 15m Indicators (Entry/Exit)
        df_15m['SMA_Fast'] = ta.sma(df_15m['Close'], length=self.fast_period)
        df_15m['SMA_Slow'] = ta.sma(df_15m['Close'], length=self.slow_period)
        
        # 2. Calculate 1H Indicators (Trend Filter)
        df_1h['EMA_Trend'] = ta.ema(df_1h['Close'], length=self.trend_period)
        
        return df_15m, df_1h

    def check_signal(self, row_15m, row_1h):
        """
        Returns 'BUY', 'SELL', or None based on the rules.
        """
        # Determine Trend from 1H Data
        # If current 1H Close is above the 50 EMA, we are in an UPTREND
        is_uptrend = row_1h['Close'] > row_1h['EMA_Trend']
        
        # Crossover Logic
        crossover_up = row_15m['SMA_Fast'] > row_15m['SMA_Slow']
        crossover_down = row_15m['SMA_Fast'] < row_15m['SMA_Slow']

        # ENTRY RULE: Bullish Crossover AND Uptrend
        if crossover_up and is_uptrend:
            return 'BUY'
        
        # EXIT RULE: Bearish Crossover (regardless of trend)
        elif crossover_down:
            return 'SELL'
            
        return None