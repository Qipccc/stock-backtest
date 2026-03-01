#!/usr/bin/env python3
"""
股票回测框架 - 主入口
"""
import argparse
import sys
from data_fetcher import fetch_stock_data, fetch_stock_data_range
from backtest import run_backtest, print_backtest_results


def parse_args():
    parser = argparse.ArgumentParser(
        description='股票回测框架',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python main.py --ticker AAPL --strategy ma_cross
  python main.py --ticker 600519.SS --strategy rsi --cash 500000
  python main.py --ticker TSLA --strategy macd --period 3y
  python main.py --ticker AAPL --strategy ma_cross --fast 5 --slow 20
        '''
    )
    
    parser.add_argument('--ticker', '-t', type=str, required=True,
                        help='股票代码 (如 AAPL, 600519.SS, TSLA)')
    parser.add_argument('--strategy', '-s', type=str, default='ma_cross',
                        choices=['ma_cross', 'rsi', 'macd'],
                        help='交易策略 (默认: ma_cross)')
    parser.add_argument('--period', '-p', type=str, default='2y',
                        help='数据周期: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max (默认: 2y)')
    parser.add_argument('--start', type=str,
                        help='开始日期 (YYYY-MM-DD, 优先级高于 --period)')
    parser.add_argument('--end', type=str,
                        help='结束日期 (YYYY-MM-DD)')
    parser.add_argument('--cash', '-c', type=float, default=100000,
                        help='初始资金 (默认: 100000)')
    parser.add_argument('--commission', type=float, default=0.001,
                        help='手续费率 (默认: 0.001 = 0.1%%)')
    
    # 策略参数
    parser.add_argument('--fast', type=int, default=10,
                        help='快线周期 (用于 ma_cross)')
    parser.add_argument('--slow', type=int, default=30,
                        help='慢线周期 (用于 ma_cross)')
    parser.add_argument('--rsi-period', type=int, default=14,
                        help='RSI 周期 (用于 rsi)')
    parser.add_argument('--rsi-low', type=int, default=30,
                        help='RSI 低位阈值 (用于 rsi)')
    parser.add_argument('--rsi-high', type=int, default=70,
                        help='RSI 高位阈值 (用于 rsi)')
    
    return parser.parse_args()


def main():
    args = parse_args()
    
    print(f"\n📈 股票回测框架")
    print(f"{'='*50}")
    
    # 获取数据
    try:
        if args.start and args.end:
            data = fetch_stock_data_range(args.ticker, args.start, args.end)
        else:
            data = fetch_stock_data(args.ticker, args.period)
    except Exception as e:
        print(f"❌ 获取数据失败: {e}")
        sys.exit(1)
    
    # 准备策略参数
    strategy_params = {}
    if args.strategy == 'ma_cross':
        strategy_params['fast_period'] = args.fast
        strategy_params['slow_period'] = args.slow
    elif args.strategy == 'rsi':
        strategy_params['rsi_period'] = args.rsi_period
        strategy_params['rsi_low'] = args.rsi_low
        strategy_params['rsi_high'] = args.rsi_high
    elif args.strategy == 'macd':
        strategy_params['fast_period'] = 12
        strategy_params['slow_period'] = 26
        strategy_params['signal_period'] = 9
    
    # 运行回测
    try:
        cerebro, results = run_backtest(
            data_df=data,
            strategy_name=args.strategy,
            initial_cash=args.cash,
            commission=args.commission,
            **strategy_params
        )
        print_backtest_results(cerebro, results)
    except Exception as e:
        print(f"❌ 回测失败: {e}")
        sys.exit(1)
    
    print("✅ 回测完成!")


if __name__ == "__main__":
    main()
