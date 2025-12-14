# Trading Signal Generator

A comprehensive Python-based trading signal generator that analyzes stock price data and generates buy/sell signals using multiple technical indicators including RSI, MACD, and Bollinger Bands.

## Features

- **Technical Indicators**: RSI, MACD, Bollinger Bands, Moving Averages
- **Signal Generation**: Multi-indicator weighted signal system
- **Data Fetching**: Automatic stock data retrieval using Yahoo Finance
- **Backtesting**: Simple backtesting engine with performance metrics
- **Visualization**: Comprehensive charts and analysis dashboards
- **Comparison Tools**: Multi-stock analysis and comparison

## Installation

1. **Prerequisites**: Python 3.7 or higher

2. **Install required packages**:
```bash
pip install pandas numpy yfinance matplotlib seaborn scipy
```

3. **Download the files**:
   - `technical_indicators.py` - Technical indicator calculations
   - `trading_signal_generator.py` - Main signal generator class
   - `visualization.py` - Plotting and visualization tools
   - `example_usage.py` - Example usage and demonstrations

## Quick Start

```python
from trading_signal_generator import TradingSignalGenerator
from visualization import TradingVisualizer

# Create signal generator
generator = TradingSignalGenerator()

# Fetch and analyze Apple stock
data = generator.fetch_data("AAPL", period="1y")
signals = generator.generate_signals()

# Get analysis summary
summary = generator.get_signal_summary()
print(f"Latest action: {summary['latest_action']}")
print(f"Strategy signals - Buy: {summary['buy_signals']}, Sell: {summary['sell_signals']}")

# Run backtest
backtest = generator.backtest_simple(initial_capital=10000)
print(f"Strategy return: {backtest['total_return_pct']:.2f}%")

# Create visualizations
visualizer = TradingVisualizer()
visualizer.create_comprehensive_dashboard(signals, backtest, "AAPL")
```

## Technical Indicators

### 1. RSI (Relative Strength Index)
- **Purpose**: Identifies overbought/oversold conditions
- **Signals**: 
  - Buy when RSI < 30 (oversold)
  - Sell when RSI > 70 (overbought)
- **Parameters**: `rsi_period` (default: 14)

### 2. MACD (Moving Average Convergence Divergence)
- **Purpose**: Trend following momentum indicator
- **Signals**:
  - Buy when MACD line crosses above signal line
  - Sell when MACD line crosses below signal line
- **Parameters**: `macd_fast` (12), `macd_slow` (26), `macd_signal` (9)

### 3. Bollinger Bands
- **Purpose**: Volatility and mean reversion indicator
- **Signals**:
  - Buy when price touches lower band
  - Sell when price touches upper band
- **Parameters**: `bb_period` (20), `bb_std_dev` (2.0)

### 4. Moving Averages
- **Purpose**: Trend direction identification
- **Signals**:
  - Bullish when short MA > long MA
  - Bearish when short MA < long MA
- **Parameters**: `ma_short` (10), `ma_long` (30)

## Signal Generation Logic

The system uses a **weighted voting mechanism**:

```python
signal_weights = {
    'RSI_Signal': 0.25,      # 25% weight
    'MACD_Signal': 0.30,     # 30% weight  
    'BB_Signal': 0.25,       # 25% weight
    'MA_Signal': 0.20        # 20% weight
}
```

**Final Action Determination**:
- **BUY**: Combined signal ≥ 0.5
- **SELL**: Combined signal ≤ -0.5  
- **HOLD**: -0.5 < Combined signal < 0.5

## Usage Examples

### Example 1: Basic Analysis
```python
# Run the complete example
python example_usage.py
```

### Example 2: Custom Parameters
```python
# Create generator with custom settings
generator = TradingSignalGenerator(
    rsi_period=10,           # More sensitive RSI
    rsi_oversold=35,         # Less extreme thresholds
    rsi_overbought=65,
    macd_fast=8,             # Faster MACD
    macd_slow=21,
    bb_period=15,            # Shorter Bollinger period
    ma_short=5,              # Shorter moving averages
    ma_long=20
)
```

### Example 3: Multi-Stock Comparison
```python
from example_usage import compare_stocks

tech_stocks = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"]
compare_stocks(tech_stocks, period="6mo")
```

## API Reference

### TradingSignalGenerator Class

#### Methods:
- `fetch_data(symbol, period)` - Fetch stock data from Yahoo Finance
- `calculate_all_indicators()` - Calculate technical indicators
- `generate_signals()` - Generate trading signals
- `get_latest_signals(n)` - Get recent n signals
- `get_signal_summary()` - Get signal statistics
- `backtest_simple(initial_capital)` - Run simple backtest

#### Parameters:
- `rsi_period` (int): RSI calculation period (default: 14)
- `rsi_oversold` (float): RSI oversold threshold (default: 30)
- `rsi_overbought` (float): RSI overbought threshold (default: 70)
- `macd_fast` (int): MACD fast EMA period (default: 12)
- `macd_slow` (int): MACD slow EMA period (default: 26)
- `macd_signal` (int): MACD signal line period (default: 9)
- `bb_period` (int): Bollinger Bands period (default: 20)
- `bb_std_dev` (float): Bollinger Bands standard deviation (default: 2.0)
- `ma_short` (int): Short MA period (default: 10)
- `ma_long` (int): Long MA period (default: 30)

### TradingVisualizer Class

#### Methods:
- `plot_price_and_signals()` - Plot price chart with signals
- `plot_technical_indicators()` - Plot indicator subplots
- `plot_signal_distribution()` - Plot signal statistics
- `plot_backtest_results()` - Plot backtest performance
- `create_comprehensive_dashboard()` - Generate complete dashboard

## Output Examples

### Signal Summary
```
📊 SIGNAL SUMMARY
----------------------------------------
Total periods analyzed: 252
Buy signals: 45 (17.9%)
Sell signals: 38 (15.1%)
Hold periods: 169 (67.1%)

🎯 CURRENT STATUS
----------------------------------------
Latest price: $175.43
Latest RSI: 52.3
Current action: HOLD
Signal strength: 0.125
```

### Backtest Results
```
💰 BACKTEST RESULTS
----------------------------------------
Initial capital: $10,000.00
Final value: $12,450.75
Strategy return: 24.51%
Buy & Hold return: 18.32%
Number of trades: 12
✅ Strategy outperformed Buy & Hold!
```

## Visualizations

The system generates four types of plots:

1. **Price Chart**: Stock price with Bollinger Bands, moving averages, and buy/sell signals
2. **Technical Indicators**: RSI, MACD, and Bollinger Band position in separate subplots
3. **Signal Distribution**: Pie chart of signal types and histogram of signal strengths
4. **Backtest Results**: Portfolio value over time vs buy-and-hold strategy

## Customization

### Adjusting Signal Sensitivity
- **More Conservative**: Increase thresholds (RSI: 25/75, Signal threshold: 0.7)
- **More Aggressive**: Decrease thresholds (RSI: 35/65, Signal threshold: 0.3)

### Adding New Indicators
1. Add calculation function to `technical_indicators.py`
2. Update `calculate_all_indicators()` in main class
3. Modify signal generation logic in `generate_signals()`

### Custom Signal Weights
```python
# Modify weights in generate_signals() method
signal_weights = {
    'RSI_Signal': 0.40,      # Increase RSI influence
    'MACD_Signal_Flag': 0.35,
    'BB_Signal': 0.15,
    'MA_Signal': 0.10        # Decrease MA influence
}
```

## Limitations & Disclaimers

⚠️ **Important**: This tool is for educational and research purposes only. 

- **Not Financial Advice**: Do not use for actual trading without proper validation
- **Past Performance**: Historical backtests don't guarantee future results
- **Market Conditions**: Indicators may perform differently in various market conditions
- **Transaction Costs**: Backtests don't include fees, slippage, or taxes
- **Lag**: All indicators are based on historical data and have inherent lag

## Troubleshooting

### Common Issues:

1. **"No data found"**: Check symbol spelling and internet connection
2. **Import errors**: Ensure all required packages are installed
3. **Plot not showing**: Run `plt.show()` or use Jupyter notebook
4. **Memory issues**: Reduce data period or use smaller datasets

### Performance Tips:

- Use shorter periods (3mo, 6mo) for faster processing
- Limit number of stocks in comparison analysis
- Adjust plot figure size for better display

## Contributing

Feel free to enhance the system by:
- Adding new technical indicators
- Improving signal generation logic
- Implementing advanced backtesting features
- Adding risk management tools

## License

This project is provided as-is for educational purposes. Use at your own risk.