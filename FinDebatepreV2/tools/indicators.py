"""
Real-time technical indicators via yfinance (free).
Calculates RSI, MACD, Bollinger Bands, MAs, and volume trend
from live historical data.
"""

import yfinance as yf
import pandas as pd


# ── Helpers ───────────────────────────────────────────────────────────────────

def _calculate_rsi(close: pd.Series, window: int = 14) -> float:
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return round(float(rsi.iloc[-1]), 2)


def _calculate_macd(close: pd.Series):
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    macd_line = ema12 - ema26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    histogram = macd_line - signal_line
    return (
        round(float(macd_line.iloc[-1]), 4),
        round(float(signal_line.iloc[-1]), 4),
        round(float(histogram.iloc[-1]), 4),
    )


def _calculate_bollinger(close: pd.Series, window: int = 20):
    ma = close.rolling(window).mean()
    std = close.rolling(window).std()
    upper = ma + 2 * std
    lower = ma - 2 * std
    return (
        round(float(upper.iloc[-1]), 2),
        round(float(ma.iloc[-1]), 2),
        round(float(lower.iloc[-1]), 2),
    )


# ── Public function used by quant_agent.py ────────────────────────────────────

def get_technical_indicators(ticker: str) -> dict:
    """
    Fetches 6 months of daily OHLCV data and returns a comprehensive
    set of real-time technical indicators.
    """
    stock = yf.Ticker(ticker)
    hist = stock.history(period="6mo")

    if hist.empty:
        return {
            "error": f"No historical data found for {ticker}",
            "rsi": 0, "ma50": 0, "ma200": 0
        }

    close = hist["Close"]
    volume = hist["Volume"]

    # Moving Averages
    ma50  = close.rolling(50).mean().iloc[-1]
    ma200 = close.rolling(200).mean().iloc[-1]
    ema20 = close.ewm(span=20, adjust=False).mean().iloc[-1]

    # Price vs MAs
    current_price = round(float(close.iloc[-1]), 2)
    ma50_f  = round(float(ma50), 2)
    ma200_f = round(float(ma200), 2) if len(close) >= 200 else None

    # RSI
    rsi = _calculate_rsi(close)
    rsi_signal = (
        "Overbought (>70)" if rsi > 70
        else "Oversold (<30)" if rsi < 30
        else "Neutral (30-70)"
    )

    # MACD
    macd_line, macd_signal, macd_hist = _calculate_macd(close)
    macd_trend = "Bullish" if macd_line > macd_signal else "Bearish"

    # Bollinger Bands
    bb_upper, bb_mid, bb_lower = _calculate_bollinger(close)
    if current_price > bb_upper:
        bb_position = "Above upper band (overbought zone)"
    elif current_price < bb_lower:
        bb_position = "Below lower band (oversold zone)"
    else:
        bb_position = "Within bands (normal range)"

    # Golden / Death cross
    if ma200_f:
        cross = "Golden Cross (bullish)" if ma50_f > ma200_f else "Death Cross (bearish)"
    else:
        cross = "Insufficient data for 200MA cross"

    # Volume trend (compare last 5 days avg vs 20 days avg)
    vol_5d  = volume.iloc[-5:].mean()
    vol_20d = volume.iloc[-20:].mean()
    vol_trend = "High volume (above avg)" if vol_5d > vol_20d * 1.1 else (
        "Low volume (below avg)" if vol_5d < vol_20d * 0.9 else "Average volume"
    )

    # Overall trend direction
    trend = "Uptrend" if current_price > ma50_f > (ma200_f or 0) else (
        "Downtrend" if current_price < ma50_f else "Sideways/Mixed"
    )

    return {
        # Core indicators
        "currentPrice":   current_price,
        "rsi":            rsi,
        "rsiSignal":      rsi_signal,

        # Moving Averages
        "ma50":           ma50_f,
        "ma200":          ma200_f if ma200_f else "N/A (< 200 days data)",
        "ema20":          round(float(ema20), 2),
        "maCross":        cross,

        # MACD
        "macdLine":       macd_line,
        "macdSignal":     macd_signal,
        "macdHistogram":  macd_hist,
        "macdTrend":      macd_trend,

        # Bollinger Bands
        "bbUpper":        bb_upper,
        "bbMiddle":       bb_mid,
        "bbLower":        bb_lower,
        "bbPosition":     bb_position,

        # Volume
        "volumeTrend":    vol_trend,
        "avgVolume5d":    round(float(vol_5d)),
        "avgVolume20d":   round(float(vol_20d)),

        # Summary
        "overallTrend":   trend,
    }
