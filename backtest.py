"""
回测引擎模块
"""
import backtrader as bt
import pandas as pd
from datetime import datetime
from strategy import STRATEGY_MAP


def run_backtest(
    data_df: pd.DataFrame,
    strategy_name: str = 'ma_cross',
    initial_cash: float = 100000,
    commission: float = 0.001,
    **strategy_params
) -> bt.Cerebro:
    """
    运行回测
    
    Args:
        data_df: 股票数据 DataFrame
        strategy_name: 策略名称 (ma_cross, rsi, macd)
        initial_cash: 初始资金
        commission: 手续费率
        **strategy_params: 策略参数
    
    Returns:
        cerebro 实例
    """
    # 创建大脑
    cerebro = bt.Cerebro()
    
    # 添加数据
    data_feed = bt.feeds.PandasData(dataname=data_df)
    cerebro.adddata(data_feed)
    
    # 添加策略
    strategy_class = STRATEGY_MAP.get(strategy_name)
    if not strategy_class:
        raise ValueError(f"未知策略: {strategy_name}, 可用: {list(STRATEGY_MAP.keys())}")
    
    cerebro.addstrategy(strategy_class, **strategy_params)
    
    # 设置初始资金
    cerebro.broker.setcash(initial_cash)
    
    # 设置手续费
    cerebro.broker.setcommission(commission=commission)
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
    
    print(f"\n{'='*50}")
    print(f"回测配置")
    print(f"{'='*50}")
    print(f"策略: {strategy_name}")
    print(f"初始资金: ¥{initial_cash:,.2f}")
    print(f"手续费: {commission*100:.2f}%")
    print(f"{'='*50}\n")
    
    # 运行回测
    results = cerebro.run()
    
    return cerebro, results[0]


def print_backtest_results(cerebro, results):
    """打印回测结果"""
    # 获取分析器结果
    sharpe = results.analyzers.sharpe.get_analysis()
    drawdown = results.analyzers.drawdown.get_analysis()
    returns = results.analyzers.returns.get_analysis()
    trades = results.analyzers.trades.get_analysis()
    
    # 最终资产
    final_value = cerebro.broker.getvalue()
    initial_cash = cerebro.broker.startingcash
    total_return = (final_value - initial_cash) / initial_cash * 100
    
    print(f"\n{'='*50}")
    print(f"回测结果")
    print(f"{'='*50}")
    print(f"初始资金:   ¥{initial_cash:,.2f}")
    print(f"最终资产:   ¥{final_value:,.2f}")
    print(f"总收益率:   {total_return:+.2f}%")
    print(f"{'-'*50}")
    
    # 夏普比率
    if sharpe.get('sharperatio'):
        print(f"夏普比率:   {sharpe['sharperatio']:.2f}")
    
    # 回撤
    if drawdown.get('max'):
        max_dd = drawdown['max'].get('drawdown', 0)
        print(f"最大回撤:   {max_dd:.2f}%")
    
    # 交易统计
    if trades.get('total'):
        total_trades = trades['total'].get('total', 0)
        won = trades.get('won', {}).get('total', 0)
        lost = trades.get('lost', {}).get('total', 0)
        print(f"总交易次数: {total_trades}")
        print(f"盈利次数:   {won}")
        print(f"亏损次数:   {lost}")
        if total_trades > 0:
            win_rate = won / total_trades * 100
            print(f"胜率:       {win_rate:.1f}%")
    
    print(f"{'='*50}\n")


if __name__ == "__main__":
    # 测试
    from data_fetcher import fetch_stock_data
    
    df = fetch_stock_data("AAPL", "2y")
    cerebro, results = run_backtest(df, "ma_cross", initial_cash=100000)
    print_backtest_results(cerebro, results)
