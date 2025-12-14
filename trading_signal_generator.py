"""
Trading Signal Generator

A comprehensive trading signal generator that analyzes stock price data
and generates buy/sell signals based on multiple technical indicators.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import warnings

from technical_indicators import (
    calculate_rsi, calculate_macd, calculate_bollinger_bands,
    calculate_moving_averages
)


class TradingSignalGenerator:
    """
    A class to generate trading signals based on technical indicators.
    """
    
    def __init__(self, 
                 rsi_period: int = 14,
                 rsi_oversold: float = 30,
                 rsi_overbought: float = 70,
                 macd_fast: int = 12,
                 macd_slow: int = 26,
                 macd_signal: int = 9,
                 bb_period: int = 20,
                 bb_std_dev: float = 2.0,
                 ma_short: int = 10,
                 ma_long: int = 30):
        """
        Initialize the Trading Signal Generator with indicator parameters.
        
        Args:
            rsi_period: RSI calculation period
            rsi_oversold: RSI oversold threshold
            rsi_overbought: RSI overbought threshold
            macd_fast: MACD fast EMA period
            macd_slow: MACD slow EMA period
            macd_signal: MACD signal line period
            bb_period: Bollinger Bands period
            bb_std_dev: Bollinger Bands standard deviation multiplier
            ma_short: Short-term moving average period
            ma_long: Long-term moving average period
        """
        self.rsi_period = rsi_period
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.macd_fast = macd_fast
        self.macd_slow = macd_slow
        self.macd_signal = macd_signal
        self.bb_period = bb_period
        self.bb_std_dev = bb_std_dev
        self.ma_short = ma_short
        self.ma_long = ma_long
        
        self.data = None
        self.signals = None
    
    def fetch_data(self, symbol: str, period: str = "1y") -> pd.DataFrame:
        """
        Fetch stock price data from Yahoo Finance.
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL', 'TSLA')
            period: Time period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
        
        Returns:
            DataFrame with stock price data
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            
            if data.empty:
                raise ValueError(f"No data found for symbol {symbol}")
            
            # Reset index to make Date a column
            data.reset_index(inplace=True)
            
            self.data = data
            return data
            
        except Exception as e:
            print(f"Error fetching data for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def calculate_all_indicators(self) -> pd.DataFrame:
        """
        Calculate all technical indicators for the loaded data.
        
        Returns:
            DataFrame with all indicators added
        """
        if self.data is None or self.data.empty:
            raise ValueError("No data loaded. Please fetch data first.")
        
        df = self.data.copy()
        
        # Calculate RSI
        df['RSI'] = calculate_rsi(df['Close'], self.rsi_period)
        
        # Calculate MACD
        macd_line, signal_line, histogram = calculate_macd(
            df['Close'], self.macd_fast, self.macd_slow, self.macd_signal
        )
        df['MACD'] = macd_line
        df['MACD_Signal'] = signal_line
        df['MACD_Histogram'] = histogram
        
        # Calculate Bollinger Bands
        bb_upper, bb_middle, bb_lower = calculate_bollinger_bands(
            df['Close'], self.bb_period, self.bb_std_dev
        )
        df['BB_Upper'] = bb_upper
        df['BB_Middle'] = bb_middle
        df['BB_Lower'] = bb_lower
        
        # Calculate Moving Averages
        ma_short, ma_long = calculate_moving_averages(
            df['Close'], self.ma_short, self.ma_long
        )
        df['MA_Short'] = ma_short
        df['MA_Long'] = ma_long
        
        # Calculate Bollinger Band position
        df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
        
        self.data = df
        return df
    
    def generate_signals(self) -> pd.DataFrame:
        """
        Generate buy/sell signals based on technical indicators.
        
        Returns:
            DataFrame with signals added
        """
        if self.data is None or 'RSI' not in self.data.columns:
            self.calculate_all_indicators()
        
        df = self.data.copy()
        
        # Initialize signal columns
        df['RSI_Signal'] = 0
        df['MACD_Signal_Flag'] = 0
        df['BB_Signal'] = 0
        df['MA_Signal'] = 0
        df['Combined_Signal'] = 0
        df['Action'] = 'HOLD'
        
        # RSI Signals
        df.loc[df['RSI'] < self.rsi_oversold, 'RSI_Signal'] = 1  # Oversold - Buy signal
        df.loc[df['RSI'] > self.rsi_overbought, 'RSI_Signal'] = -1  # Overbought - Sell signal
        
        # MACD Signals (MACD line crossing signal line)
        df['MACD_Signal_Flag'] = np.where(
            (df['MACD'] > df['MACD_Signal']) & (df['MACD'].shift(1) <= df['MACD_Signal'].shift(1)), 1,
            np.where(
                (df['MACD'] < df['MACD_Signal']) & (df['MACD'].shift(1) >= df['MACD_Signal'].shift(1)), -1, 0
            )
        )
        
        # Bollinger Bands Signals
        df.loc[df['Close'] < df['BB_Lower'], 'BB_Signal'] = 1  # Price below lower band - Buy
        df.loc[df['Close'] > df['BB_Upper'], 'BB_Signal'] = -1  # Price above upper band - Sell
        
        # Moving Average Signals
        df.loc[df['MA_Short'] > df['MA_Long'], 'MA_Signal'] = 1  # Short MA above Long MA - Bullish
        df.loc[df['MA_Short'] < df['MA_Long'], 'MA_Signal'] = -1  # Short MA below Long MA - Bearish
        
        # Combined Signal (majority vote with weights)
        signal_weights = {
            'RSI_Signal': 0.25,
            'MACD_Signal_Flag': 0.30,
            'BB_Signal': 0.25,
            'MA_Signal': 0.20
        }
        
        df['Combined_Signal'] = (
            df['RSI_Signal'] * signal_weights['RSI_Signal'] +
            df['MACD_Signal_Flag'] * signal_weights['MACD_Signal_Flag'] +
            df['BB_Signal'] * signal_weights['BB_Signal'] +
            df['MA_Signal'] * signal_weights['MA_Signal']
        )
        
        # Generate final action based on combined signal
        buy_threshold = 0.5
        sell_threshold = -0.5
        
        df.loc[df['Combined_Signal'] >= buy_threshold, 'Action'] = 'BUY'
        df.loc[df['Combined_Signal'] <= sell_threshold, 'Action'] = 'SELL'
        
        self.signals = df
        return df
    
    def get_latest_signals(self, n: int = 10) -> pd.DataFrame:
        """
        Get the latest n signals.
        
        Args:
            n: Number of latest signals to return
        
        Returns:
            DataFrame with latest signals
        """
        if self.signals is None:
            self.generate_signals()
        
        return self.signals.tail(n)[['Date', 'Close', 'RSI', 'MACD', 'MACD_Signal',
                                   'BB_Position', 'MA_Short', 'MA_Long', 'Combined_Signal', 'Action']]
    
    def get_signal_summary(self) -> Dict:
        """
        Get a summary of generated signals.
        
        Returns:
            Dictionary with signal statistics
        """
        if self.signals is None:
            self.generate_signals()
        
        total_signals = len(self.signals)
        buy_signals = len(self.signals[self.signals['Action'] == 'BUY'])
        sell_signals = len(self.signals[self.signals['Action'] == 'SELL'])
        hold_signals = len(self.signals[self.signals['Action'] == 'HOLD'])
        
        latest_signal = self.signals.iloc[-1]
        
        return {
            'total_periods': total_signals,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'hold_signals': hold_signals,
            'buy_percentage': (buy_signals / total_signals) * 100,
            'sell_percentage': (sell_signals / total_signals) * 100,
            'hold_percentage': (hold_signals / total_signals) * 100,
            'latest_price': latest_signal['Close'],
            'latest_rsi': latest_signal['RSI'],
            'latest_action': latest_signal['Action'],
            'latest_signal_strength': latest_signal['Combined_Signal']
        }
    
    def backtest_simple(self, initial_capital: float = 10000) -> Dict:
        """
        Perform a simple backtest of the trading strategy.
        
        Args:
            initial_capital: Starting capital for backtest
        
        Returns:
            Dictionary with backtest results
        """
        if self.signals is None:
            self.generate_signals()
        
        df = self.signals.copy()
        capital = initial_capital
        shares = 0
        trades = []
        
        for i in range(len(df)):
            current_price = df.iloc[i]['Close']
            action = df.iloc[i]['Action']
            date = df.iloc[i]['Date']
            
            if action == 'BUY' and shares == 0:
                # Buy shares with all available capital
                shares = capital / current_price
                capital = 0
                trades.append({
                    'date': date,
                    'action': 'BUY',
                    'price': current_price,
                    'shares': shares,
                    'portfolio_value': shares * current_price
                })
            
            elif action == 'SELL' and shares > 0:
                # Sell all shares
                capital = shares * current_price
                trades.append({
                    'date': date,
                    'action': 'SELL',
                    'price': current_price,
                    'shares': shares,
                    'portfolio_value': capital
                })
                shares = 0
        
        # Calculate final portfolio value
        final_price = df.iloc[-1]['Close']
        final_value = capital + (shares * final_price)
        
        # Calculate returns
        total_return = (final_value - initial_capital) / initial_capital * 100
        buy_hold_return = (final_price - df.iloc[0]['Close']) / df.iloc[0]['Close'] * 100
        
        return {
            'initial_capital': initial_capital,
            'final_value': final_value,
            'total_return_pct': total_return,
            'buy_hold_return_pct': buy_hold_return,
            'number_of_trades': len(trades),
            'trades': trades
        }