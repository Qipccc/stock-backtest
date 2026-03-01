"""
交易策略模块
"""
import backtrader as bt
import pandas as pd


class MovingAverageCrossStrategy(bt.Strategy):
    """
    移动平均线交叉策略
    - 快线 > 慢线 -> 买入
    - 快线 < 慢线 -> 卖出
    """
    params = (
        ('fast_period', 10),
        ('slow_period', 30),
    )
    
    def __init__(self):
        self.dataclose = self.datas[0].close
        
        # 计算移动平均线
        self.sma_fast = bt.indicators.SimpleMovingAverage(
            self.datas[0], period=self.params.fast_period
        )
        self.sma_slow = bt.indicators.SimpleMovingAverage(
            self.datas[0], period=self.params.slow_period
        )
        
        # 交叉信号
        self.crossover = bt.indicators.CrossOver(self.sma_fast, self.sma_slow)
        
    def next(self):
        if not self.position:
            # 没有持仓，快线穿过慢线 -> 买入
            if self.crossover > 0:
                self.buy()
        else:
            # 有持仓，快线下穿慢线 -> 卖出
            if self.crossover < 0:
                self.sell()


class RSIStrategy(bt.Strategy):
    """
    RSI 策略
    - RSI < 30 -> 超卖，买入
    - RSI > 70 -> 超卖，卖出
    """
    params = (
        ('rsi_period', 14),
        ('rsi_low', 30),
        ('rsi_high', 70),
    )
    
    def __init__(self):
        self.dataclose = self.datas[0].close
        
        self.rsi = bt.indicators.RSI(
            self.datas[0].close, period=self.params.rsi_period
        )
        
    def next(self):
        if not self.position:
            # RSI 超卖 -> 买入
            if self.rsi < self.params.rsi_low:
                self.buy()
        else:
            # RSI 超买 -> 卖出
            if self.rsi > self.params.rsi_high:
                self.sell()


class MACDStrategy(bt.Strategy):
    """
    MACD 策略
    - MACD 信号线金叉 -> 买入
    - MACD 信号线死叉 -> 卖出
    """
    params = (
        ('fast_period', 12),
        ('slow_period', 26),
        ('signal_period', 9),
    )
    
    def __init__(self):
        self.dataclose = self.datas[0].close
        
        macd = bt.indicators.MACD(
            self.datas[0].close,
            period_me1=self.params.fast_period,
            period_me2=self.params.slow_period,
            period_signal=self.params.signal_period
        )
        
        self.macd = macd.macd
        self.signal = macd.signal
        self.crossover = bt.indicators.CrossOver(self.macd, self.signal)
        
    def next(self):
        if not self.position:
            if self.crossover > 0:
                self.buy()
        else:
            if self.crossover < 0:
                self.sell()


# 策略映射
STRATEGY_MAP = {
    'ma_cross': MovingAverageCrossStrategy,
    'rsi': RSIStrategy,
    'macd': MACDStrategy,
}
