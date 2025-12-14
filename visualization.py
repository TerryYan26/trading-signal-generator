"""
Visualization Module for Trading Signal Generator

This module provides comprehensive plotting capabilities for visualizing
stock price data, technical indicators, and trading signals.
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional, List, Tuple
from datetime import datetime


class TradingVisualizer:
    """
    A class to create comprehensive visualizations for trading analysis.
    """
    
    def __init__(self, style: str = 'seaborn-v0_8', figsize: Tuple[int, int] = (15, 12)):
        """
        Initialize the visualizer.
        
        Args:
            style: Matplotlib style to use
            figsize: Figure size as (width, height)
        """
        plt.style.use('default')  # Use default style as seaborn styles may not be available
        sns.set_palette("husl")
        self.figsize = figsize
    
    def plot_price_and_signals(self, df: pd.DataFrame, symbol: str = "Stock") -> None:
        """
        Plot stock price with buy/sell signals.
        
        Args:
            df: DataFrame with price data and signals
            symbol: Stock symbol for title
        """
        fig, ax = plt.subplots(figsize=self.figsize)
        
        # Plot price
        ax.plot(df['Date'], df['Close'], label='Close Price', linewidth=2, color='black')
        
        # Plot moving averages
        if 'MA_Short' in df.columns:
            ax.plot(df['Date'], df['MA_Short'], label=f'MA Short', alpha=0.7, color='blue')
        if 'MA_Long' in df.columns:
            ax.plot(df['Date'], df['MA_Long'], label=f'MA Long', alpha=0.7, color='red')
        
        # Plot Bollinger Bands
        if all(col in df.columns for col in ['BB_Upper', 'BB_Middle', 'BB_Lower']):
            ax.plot(df['Date'], df['BB_Upper'], label='BB Upper', alpha=0.5, color='gray', linestyle='--')
            ax.plot(df['Date'], df['BB_Middle'], label='BB Middle', alpha=0.5, color='gray', linestyle='-')
            ax.plot(df['Date'], df['BB_Lower'], label='BB Lower', alpha=0.5, color='gray', linestyle='--')
            ax.fill_between(df['Date'], df['BB_Upper'], df['BB_Lower'], alpha=0.1, color='gray')
        
        # Plot buy/sell signals
        if 'Action' in df.columns:
            buy_signals = df[df['Action'] == 'BUY']
            sell_signals = df[df['Action'] == 'SELL']
            
            if not buy_signals.empty:
                ax.scatter(buy_signals['Date'], buy_signals['Close'], 
                          marker='^', color='green', s=100, label='Buy Signal', zorder=5)
            
            if not sell_signals.empty:
                ax.scatter(sell_signals['Date'], sell_signals['Close'], 
                          marker='v', color='red', s=100, label='Sell Signal', zorder=5)
        
        ax.set_title(f'{symbol} - Price Chart with Trading Signals', fontsize=16, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Price ($)', fontsize=12)
        ax.legend(loc='best')
        ax.grid(True, alpha=0.3)
        
        # Format x-axis
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    def plot_technical_indicators(self, df: pd.DataFrame, symbol: str = "Stock") -> None:
        """
        Plot technical indicators in separate subplots.
        
        Args:
            df: DataFrame with indicator data
            symbol: Stock symbol for title
        """
        fig, axes = plt.subplots(3, 1, figsize=(self.figsize[0], self.figsize[1] + 4))
        
        # RSI subplot
        if 'RSI' in df.columns:
            axes[0].plot(df['Date'], df['RSI'], label='RSI', color='purple', linewidth=2)
            axes[0].axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought (70)')
            axes[0].axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold (30)')
            axes[0].fill_between(df['Date'], 70, 100, alpha=0.1, color='red')
            axes[0].fill_between(df['Date'], 0, 30, alpha=0.1, color='green')
            axes[0].set_title('RSI (Relative Strength Index)', fontweight='bold')
            axes[0].set_ylabel('RSI')
            axes[0].set_ylim(0, 100)
            axes[0].legend()
            axes[0].grid(True, alpha=0.3)
        
        # MACD subplot
        if all(col in df.columns for col in ['MACD', 'MACD_Signal', 'MACD_Histogram']):
            axes[1].plot(df['Date'], df['MACD'], label='MACD Line', color='blue', linewidth=2)
            axes[1].plot(df['Date'], df['MACD_Signal'], label='Signal Line', color='red', linewidth=2)
            
            # MACD histogram
            colors = ['green' if x >= 0 else 'red' for x in df['MACD_Histogram']]
            axes[1].bar(df['Date'], df['MACD_Histogram'], label='Histogram', 
                       color=colors, alpha=0.6, width=1)
            
            axes[1].axhline(y=0, color='black', linestyle='-', alpha=0.5)
            axes[1].set_title('MACD (Moving Average Convergence Divergence)', fontweight='bold')
            axes[1].set_ylabel('MACD')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
        
        # Bollinger Band Position
        if 'BB_Position' in df.columns:
            axes[2].plot(df['Date'], df['BB_Position'], label='BB Position', color='orange', linewidth=2)
            axes[2].axhline(y=1, color='red', linestyle='--', alpha=0.7, label='Upper Band')
            axes[2].axhline(y=0, color='green', linestyle='--', alpha=0.7, label='Lower Band')
            axes[2].axhline(y=0.5, color='gray', linestyle='-', alpha=0.5, label='Middle')
            axes[2].fill_between(df['Date'], 0.8, 1, alpha=0.1, color='red')
            axes[2].fill_between(df['Date'], 0, 0.2, alpha=0.1, color='green')
            axes[2].set_title('Bollinger Band Position', fontweight='bold')
            axes[2].set_ylabel('Position (0-1)')
            axes[2].set_ylim(-0.1, 1.1)
            axes[2].legend()
            axes[2].grid(True, alpha=0.3)
        
        # Format x-axis for all subplots
        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
        
        plt.suptitle(f'{symbol} - Technical Indicators', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.show()
    
    def plot_signal_distribution(self, df: pd.DataFrame) -> None:
        """
        Plot distribution of signals.
        
        Args:
            df: DataFrame with signal data
        """
        if 'Action' not in df.columns:
            print("No signal data found in DataFrame")
            return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Signal counts
        signal_counts = df['Action'].value_counts()
        colors = ['green', 'red', 'gray']
        ax1.pie(signal_counts.values, labels=signal_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        ax1.set_title('Distribution of Trading Signals', fontweight='bold')
        
        # Signal strength histogram
        if 'Combined_Signal' in df.columns:
            ax2.hist(df['Combined_Signal'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
            ax2.axvline(x=0.5, color='green', linestyle='--', label='Buy Threshold')
            ax2.axvline(x=-0.5, color='red', linestyle='--', label='Sell Threshold')
            ax2.set_title('Signal Strength Distribution', fontweight='bold')
            ax2.set_xlabel('Signal Strength')
            ax2.set_ylabel('Frequency')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def plot_backtest_results(self, backtest_results: dict, df: pd.DataFrame) -> None:
        """
        Plot backtest results.
        
        Args:
            backtest_results: Dictionary with backtest results
            df: DataFrame with price and signal data
        """
        if not backtest_results['trades']:
            print("No trades found in backtest results")
            return
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(self.figsize[0], 10))
        
        # Portfolio value over time
        trades_df = pd.DataFrame(backtest_results['trades'])
        
        # Calculate portfolio value over time
        portfolio_values = []
        current_value = backtest_results['initial_capital']
        
        for i, row in df.iterrows():
            # Check if there's a trade on this date
            trade_on_date = trades_df[trades_df['date'] == row['Date']]
            if not trade_on_date.empty:
                current_value = trade_on_date.iloc[0]['portfolio_value']
            portfolio_values.append(current_value)
        
        ax1.plot(df['Date'], portfolio_values, label='Strategy Portfolio', linewidth=2, color='blue')
        
        # Calculate buy and hold portfolio value
        initial_shares = backtest_results['initial_capital'] / df.iloc[0]['Close']
        buy_hold_values = initial_shares * df['Close']
        ax1.plot(df['Date'], buy_hold_values, label='Buy & Hold', linewidth=2, color='gray', linestyle='--')
        
        # Mark trades
        for _, trade in trades_df.iterrows():
            color = 'green' if trade['action'] == 'BUY' else 'red'
            marker = '^' if trade['action'] == 'BUY' else 'v'
            ax1.scatter(trade['date'], trade['portfolio_value'], 
                       color=color, marker=marker, s=100, zorder=5)
        
        ax1.set_title('Portfolio Value Over Time', fontweight='bold')
        ax1.set_ylabel('Portfolio Value ($)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Performance metrics
        metrics = [
            ('Strategy Return', f"{backtest_results['total_return_pct']:.2f}%"),
            ('Buy & Hold Return', f"{backtest_results['buy_hold_return_pct']:.2f}%"),
            ('Number of Trades', str(backtest_results['number_of_trades'])),
            ('Final Value', f"${backtest_results['final_value']:.2f}")
        ]
        
        ax2.axis('off')
        table_data = []
        for metric, value in metrics:
            table_data.append([metric, value])
        
        table = ax2.table(cellText=table_data, colLabels=['Metric', 'Value'],
                         cellLoc='center', loc='center', bbox=[0, 0, 1, 1])
        table.auto_set_font_size(False)
        table.set_fontsize(12)
        table.scale(1.2, 2)
        
        # Color code the returns
        if backtest_results['total_return_pct'] > backtest_results['buy_hold_return_pct']:
            table[(1, 1)].set_facecolor('lightgreen')
        else:
            table[(1, 1)].set_facecolor('lightcoral')
        
        ax2.set_title('Backtest Performance Metrics', fontweight='bold', pad=20)
        
        # Format x-axis
        ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
        
        plt.tight_layout()
        plt.show()
    
    def create_comprehensive_dashboard(self, df: pd.DataFrame, backtest_results: dict, 
                                    symbol: str = "Stock") -> None:
        """
        Create a comprehensive dashboard with all visualizations.
        
        Args:
            df: DataFrame with all data and signals
            backtest_results: Dictionary with backtest results
            symbol: Stock symbol for title
        """
        print(f"=== {symbol} Trading Signal Analysis Dashboard ===\n")
        
        # Plot 1: Price and Signals
        print("1. Price Chart with Trading Signals")
        self.plot_price_and_signals(df, symbol)
        
        # Plot 2: Technical Indicators
        print("\n2. Technical Indicators")
        self.plot_technical_indicators(df, symbol)
        
        # Plot 3: Signal Distribution
        print("\n3. Signal Distribution Analysis")
        self.plot_signal_distribution(df)
        
        # Plot 4: Backtest Results
        if backtest_results and backtest_results['trades']:
            print("\n4. Backtest Performance")
            self.plot_backtest_results(backtest_results, df)