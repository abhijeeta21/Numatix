# Numatix Quant Developer Assignment

## Overview
This repository implements a multi-timeframe quantitative trading strategy using a modular Python architecture. The core objective is to ensure identical logic execution between historical backtesting and live trading on the Binance Testnet.

## Architecture
The system is built on a **Single Source of Truth** principle:
* `strategy.py`: Contains the core `NumatixStrategy` class. This class handles indicator calculation and signal generation. It is imported by both the backtester and the live bot to guarantee execution parity.
* `backtest.py`: Wraps the strategy in the `backtesting.py` framework for historical validation.
* `live_trading.py`: Connects to Binance Testnet via REST API and executes the same logic in real-time.

## Strategy Logic
* **Timeframe:** 15-Minute (Entry) / 1-Hour (Trend Filter)
* **Trend Filter:** Long positions are only taken if Price > 50-period EMA on the 1-Hour chart.
* **Entry Signal:** 10-period SMA crosses above 20-period SMA on the 15-Minute chart.
* **Exit Signal:** 10-period SMA crosses below 20-period SMA.

## How to Run
1.  **Install Requirements:**
    ```bash
    pip install -r requirements.txt
    ```
2.  **Run Backtest:**
    ```bash
    python backtest.py
    ```
    *Output:* `backtest_trades.csv`

3.  **Run Live Trading:**
    * Update `API_KEY` and `API_SECRET` in `live_trading.py`.
    ```bash
    python live_trading.py
    ```
    *Output:* `live_trades.csv`

4.  **Validate Parity:**
    ```bash
    python validation.py
    ```

## Validation Observations
* The modular architecture successfully ensures that the signal logic (`SMA` crossover + `EMA` filter) is identical in both environments.
* Minor discrepancies in execution price are expected due to live market slippage and HTTP latency.