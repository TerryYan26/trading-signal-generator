"""
Trading Signal Generator - Example Usage

This script demonstrates how to use the Trading Signal Generator
to analyze stock data and generate trading signals.
"""

import pandas as pd
import warnings
from trading_signal_generator import TradingSignalGenerator
from visualization import TradingVisualizer

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')


def analyze_stock(symbol: str, period: str = "1y", show_plots: bool = True):
    """
    Analyze a stock and generate trading signals.
    
    Args:
        symbol: Stock symbol (e.g., 'AAPL', 'TSLA')
        period: Time period for analysis
        show_plots: Whether to display plots
    """
    print(f"\n{'='*60}")
    print(f"ANALYZING {symbol.upper()}")
    print(f"{'='*60}")
    
    # Initialize the signal generator
    generator = TradingSignalGenerator(
        rsi_period=14,
        rsi_oversold=30,
        rsi_overbought=70,
        macd_fast=12,
        macd_slow=26,
        macd_signal=9,
        bb_period=20,
        bb_std_dev=2.0,
        ma_short=10,
        ma_long=30
    )
    
    # Fetch stock data
    print(f"Fetching {period} of data for {symbol}...")
    data = generator.fetch_data(symbol, period)
    
    if data.empty:
        print(f"❌ Failed to fetch data for {symbol}")
        return None
    
    print(f"✅ Successfully fetched {len(data)} days of data")
    print(f"Date range: {data['Date'].min().strftime('%Y-%m-%d')} to {data['Date'].max().strftime('%Y-%m-%d')}")
    print(f"Price range: ${data['Close'].min():.2f} - ${data['Close'].max():.2f}")
    
    # Calculate indicators and generate signals
    print("\nCalculating technical indicators...")
    signals_df = generator.generate_signals()
    
    # Get signal summary
    summary = generator.get_signal_summary()
    
    print("\n📊 SIGNAL SUMMARY")
    print("-" * 40)
    print(f"Total periods analyzed: {summary['total_periods']}")
    print(f"Buy signals: {summary['buy_signals']} ({summary['buy_percentage']:.1f}%)")
    print(f"Sell signals: {summary['sell_signals']} ({summary['sell_percentage']:.1f}%)")
    print(f"Hold periods: {summary['hold_signals']} ({summary['hold_percentage']:.1f}%)")
    
    print(f"\n🎯 CURRENT STATUS")
    print("-" * 40)
    print(f"Latest price: ${summary['latest_price']:.2f}")
    print(f"Latest RSI: {summary['latest_rsi']:.2f}")
    print(f"Current action: {summary['latest_action']}")
    print(f"Signal strength: {summary['latest_signal_strength']:.3f}")
    
    # Show latest signals
    print(f"\n📅 RECENT SIGNALS (Last 10 days)")
    print("-" * 40)
    recent_signals = generator.get_latest_signals(10)
    
    for _, row in recent_signals.iterrows():
        date_str = row['Date'].strftime('%Y-%m-%d')
        action_emoji = {"BUY": "🟢", "SELL": "🔴", "HOLD": "🟡"}[row['Action']]
        print(f"{date_str}: ${row['Close']:6.2f} | RSI:{row['RSI']:5.1f} | "
              f"Signal:{row['Combined_Signal']:6.3f} | {action_emoji} {row['Action']}")
    
    # Perform backtest
    print(f"\n💰 BACKTEST RESULTS")
    print("-" * 40)
    backtest = generator.backtest_simple(initial_capital=10000)
    
    print(f"Initial capital: ${backtest['initial_capital']:,.2f}")
    print(f"Final value: ${backtest['final_value']:,.2f}")
    print(f"Strategy return: {backtest['total_return_pct']:.2f}%")
    print(f"Buy & Hold return: {backtest['buy_hold_return_pct']:.2f}%")
    print(f"Number of trades: {backtest['number_of_trades']}")
    
    if backtest['total_return_pct'] > backtest['buy_hold_return_pct']:
        print("✅ Strategy outperformed Buy & Hold!")
    else:
        print("❌ Strategy underperformed Buy & Hold")
    
    # Show trades if any
    if backtest['trades']:
        print(f"\n📈 TRADE HISTORY")
        print("-" * 40)
        for i, trade in enumerate(backtest['trades'][:5]):  # Show first 5 trades
            date_str = trade['date'].strftime('%Y-%m-%d')
            action_emoji = "🟢" if trade['action'] == "BUY" else "🔴"
            print(f"{i+1}. {date_str}: {action_emoji} {trade['action']} at ${trade['price']:.2f}")
        
        if len(backtest['trades']) > 5:
            print(f"... and {len(backtest['trades']) - 5} more trades")
    
    # Create visualizations
    if show_plots:
        print(f"\n🎨 Generating visualizations...")
        visualizer = TradingVisualizer()
        visualizer.create_comprehensive_dashboard(signals_df, backtest, symbol)
    
    return {
        'data': signals_df,
        'summary': summary,
        'backtest': backtest,
        'generator': generator
    }


def compare_stocks(symbols: list, period: str = "6mo"):
    """
    Compare multiple stocks and their signal performance.
    
    Args:
        symbols: List of stock symbols
        period: Time period for analysis
    """
    print(f"\n{'='*60}")
    print("STOCK COMPARISON ANALYSIS")
    print(f"{'='*60}")
    
    results = []
    
    for symbol in symbols:
        try:
            result = analyze_stock(symbol, period, show_plots=False)
            if result:
                results.append({
                    'Symbol': symbol,
                    'Latest_Price': result['summary']['latest_price'],
                    'Strategy_Return': result['backtest']['total_return_pct'],
                    'Buy_Hold_Return': result['backtest']['buy_hold_return_pct'],
                    'Number_Trades': result['backtest']['number_of_trades'],
                    'Latest_Action': result['summary']['latest_action'],
                    'Latest_RSI': result['summary']['latest_rsi']
                })
        except Exception as e:
            print(f"❌ Error analyzing {symbol}: {str(e)}")
    
    if results:
        # Create comparison DataFrame
        comparison_df = pd.DataFrame(results)
        comparison_df = comparison_df.sort_values('Strategy_Return', ascending=False)
        
        print(f"\n📊 COMPARISON RESULTS")
        print("-" * 80)
        print(comparison_df.to_string(index=False, float_format='%.2f'))
        
        # Find best performers
        best_strategy = comparison_df.iloc[0]
        print(f"\n🏆 BEST STRATEGY PERFORMER: {best_strategy['Symbol']}")
        print(f"Strategy Return: {best_strategy['Strategy_Return']:.2f}%")
        
        best_rsi = comparison_df.loc[comparison_df['Latest_Action'] == 'BUY'].head(1)
        if not best_rsi.empty:
            print(f"\n🎯 CURRENT BUY SIGNAL: {best_rsi.iloc[0]['Symbol']}")
            print(f"RSI: {best_rsi.iloc[0]['Latest_RSI']:.2f}")


def main():
    """
    Main function to run the trading signal analysis.
    """
    print("🚀 Trading Signal Generator")
    print("=" * 60)
    
    # Example 1: Analyze a single stock
    print("\n1️⃣ SINGLE STOCK ANALYSIS")
    apple_analysis = analyze_stock("AAPL", period="1y", show_plots=True)
    
    # Example 2: Compare multiple stocks
    print("\n2️⃣ MULTIPLE STOCK COMPARISON")
    tech_stocks = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA"]
    compare_stocks(tech_stocks, period="6mo")
    
    # Example 3: Custom parameters analysis
    print("\n3️⃣ CUSTOM PARAMETERS ANALYSIS")
    
    # Create a more sensitive generator
    sensitive_generator = TradingSignalGenerator(
        rsi_period=10,           # Shorter RSI period
        rsi_oversold=35,         # Less extreme thresholds
        rsi_overbought=65,
        macd_fast=8,             # Faster MACD
        macd_slow=21,
        bb_period=15,            # Shorter Bollinger period
        ma_short=5,              # Shorter moving averages
        ma_long=20
    )
    
    print("Analyzing TSLA with more sensitive parameters...")
    data = sensitive_generator.fetch_data("TSLA", "6mo")
    if not data.empty:
        signals = sensitive_generator.generate_signals()
        summary = sensitive_generator.get_signal_summary()
        
        print(f"Sensitive analysis results:")
        print(f"Buy signals: {summary['buy_signals']} ({summary['buy_percentage']:.1f}%)")
        print(f"Current action: {summary['latest_action']}")
        
        # Quick backtest
        backtest = sensitive_generator.backtest_simple()
        print(f"Strategy return: {backtest['total_return_pct']:.2f}%")
        print(f"Number of trades: {backtest['number_of_trades']}")
    
    print(f"\n✅ Analysis complete! Check the generated plots above.")


if __name__ == "__main__":
    main()