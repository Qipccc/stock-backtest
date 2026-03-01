"""
数据获取模块
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def fetch_stock_data(ticker: str, period: str = "2y") -> pd.DataFrame:
    """
    获取股票历史数据
    
    Args:
        ticker: 股票代码 (如 AAPL, 600519.SS)
        period: 数据周期 (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
    
    Returns:
        pandas DataFrame with OHLC data
    """
    stock = yf.Ticker(ticker)
    df = stock.history(period=period)
    
    if df.empty:
        raise ValueError(f"无法获取 {ticker} 的数据")
    
    # 重命名列
    df.columns = [col.lower() for col in df.columns]
    
    print(f"✓ 已获取 {ticker} 最近 {period} 的数据 ({len(df)} 条)")
    return df


def fetch_stock_data_range(ticker: str, start: str, end: str) -> pd.DataFrame:
    """
    获取指定日期范围的数据
    
    Args:
        ticker: 股票代码
        start: 开始日期 (YYYY-MM-DD)
        end: 结束日期 (YYYY-MM-DD)
    
    Returns:
        pandas DataFrame with OHLC data
    """
    stock = yf.Ticker(ticker)
    df = stock.history(start=start, end=end)
    
    if df.empty:
        raise ValueError(f"无法获取 {ticker} 的数据 ({start} - {end})")
    
    df.columns = [col.lower() for col in df.columns]
    
    print(f"✓ 已获取 {ticker} 数据 ({start} - {end}, {len(df)} 条)")
    return df


if __name__ == "__main__":
    # 测试
    df = fetch_stock_data("AAPL", "1y")
    print(df.tail())
