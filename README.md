# Stock Backtesting Framework

股票价格回测框架，基于 yfinance + Backtrader

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
python main.py --ticker AAPL --strategy ma_cross
```

## 支持的策略

- `ma_cross` - 移动平均线交叉策略
- `rsi` - RSI 策略
