import yfinance as yf
import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from ta.trend import MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

# 讀取自選股
with open("config/stocks.json", "r", encoding="utf-8") as f:
    config = json.load(f)

stocks = config["taiwan_stocks"] + config["taiwan_etf"]

# 建立報告資料夾
os.makedirs("report", exist_ok=True)
report_path = "report/daily_report.md"

def get_stock_report(symbol):
    ticker = yf.Ticker(symbol + ".TW")
    df = ticker.history(period="3mo")

    if df.empty:
        return f"### {symbol}\n資料無法取得\n"

    close = df["Close"]

    # 技術指標
    macd = MACD(close).macd().iloc[-1]
    rsi = RSIIndicator(close).rsi().iloc[-1]
    bb = BollingerBands(close)
    bb_high = bb.bollinger_hband().iloc[-1]
    bb_low = bb.bollinger_lband().iloc[-1]

    # 當日資料
    last = df.iloc[-1]
    change = last["Close"] - last["Open"]
    pct = change / last["Open"] * 100

    return f"""
### {symbol}
- 收盤價：{last['Close']:.2f}
- 漲跌：{change:.2f}（{pct:.2f}%）
- 成交量：{int(last['Volume'])}
- MACD：{macd:.2f}
- RSI：{rsi:.2f}
- 布林通道：上軌 {bb_high:.2f} / 下軌 {bb_low:.2f}
"""

# 產生報告
with open(report_path, "w", encoding="utf-8") as f:
    f.write(f"# 每日股票報告\n")
    f.write(f"產生時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

    for s in stocks:
        f.write(get_stock_report(s))
        f.write("\n")

print("報告已產生")
