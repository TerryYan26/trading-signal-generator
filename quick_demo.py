"""
Simple demo script to test the trading signal generator
"""
from trading_signal_generator import TradingSignalGenerator
import warnings
warnings.filterwarnings('ignore')

print('=== Trading Signal Generator Demo ===')
print()

# Initialize generator
generator = TradingSignalGenerator()

# Fetch Apple stock data
print('Fetching AAPL data for 6 months...')
data = generator.fetch_data('AAPL', period='6mo')

if not data.empty:
    print(f'Successfully fetched {len(data)} days of data')
    print(f'Date range: {data["Date"].min().strftime("%Y-%m-%d")} to {data["Date"].max().strftime("%Y-%m-%d")}')
    print(f'Price range: ${data["Close"].min():.2f} - ${data["Close"].max():.2f}')
    print()
    
    # Generate signals
    print('Generating trading signals...')
    signals = generator.generate_signals()
    
    # Get summary
    summary = generator.get_signal_summary()
    
    print('=== SIGNAL SUMMARY ===')
    print(f'Total periods: {summary["total_periods"]}')
    print(f'Buy signals: {summary["buy_signals"]} ({summary["buy_percentage"]:.1f}%)')
    print(f'Sell signals: {summary["sell_signals"]} ({summary["sell_percentage"]:.1f}%)')
    print(f'Hold periods: {summary["hold_signals"]} ({summary["hold_percentage"]:.1f}%)')
    print()
    
    print('=== CURRENT STATUS ===')
    print(f'Latest price: ${summary["latest_price"]:.2f}')
    print(f'Latest RSI: {summary["latest_rsi"]:.2f}')
    print(f'Current action: {summary["latest_action"]}')
    print(f'Signal strength: {summary["latest_signal_strength"]:.3f}')
    print()
    
    # Show recent signals
    print('=== RECENT SIGNALS (Last 5 days) ===')
    recent = generator.get_latest_signals(5)
    for _, row in recent.iterrows():
        date_str = row["Date"].strftime("%Y-%m-%d")
        action_emoji = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}[row["Action"]]
        print(f'{date_str}: ${row["Close"]:6.2f} | RSI:{row["RSI"]:5.1f} | Signal:{row["Combined_Signal"]:6.3f} | {action_emoji} {row["Action"]}')
    print()
    
    # Backtest
    print('=== BACKTEST RESULTS ===')
    backtest = generator.backtest_simple(10000)
    print(f'Initial capital: ${backtest["initial_capital"]:,.2f}')
    print(f'Final value: ${backtest["final_value"]:,.2f}')
    print(f'Strategy return: {backtest["total_return_pct"]:.2f}%')
    print(f'Buy & Hold return: {backtest["buy_hold_return_pct"]:.2f}%')
    print(f'Number of trades: {backtest["number_of_trades"]}')
    
    if backtest["total_return_pct"] > backtest["buy_hold_return_pct"]:
        print('✅ Strategy outperformed Buy & Hold!')
    else:
        print('❌ Strategy underperformed Buy & Hold')
    
    print()
    print('🎉 Demo completed successfully!')
    print('📊 For visualizations, run: python example_usage.py')
    
else:
    print('❌ Failed to fetch data. Please check your internet connection.')