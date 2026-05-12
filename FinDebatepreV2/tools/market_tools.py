"""
Real-time stock data via yfinance (free, no API key required).
Fetches live price, fundamentals, volume, 52-week range,
analyst targets, and recent OHLCV for richer agent context.
"""

import yfinance as yf


def get_stock_info(ticker: str) -> dict:
    """
    Returns a comprehensive real-time snapshot of the stock.
    All data is live from Yahoo Finance via yfinance.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info

        # Live price: prefer regularMarketPrice, fallback chain
        live_price = (
            info.get("regularMarketPrice")
            or info.get("currentPrice")
            or info.get("previousClose")
        )

        # Today's intraday change
        prev_close = info.get("regularMarketPreviousClose") or info.get("previousClose")
        if live_price and prev_close:
            change = round(live_price - prev_close, 4)
            change_pct = round((change / prev_close) * 100, 2)
        else:
            change = change_pct = "N/A"

        # Recent 5-day OHLCV for quick trend context
        hist5 = stock.history(period="5d")
        recent_closes = (
            [round(p, 2) for p in hist5["Close"].tolist()]
            if not hist5.empty else []
        )
        avg_volume_5d = (
            round(hist5["Volume"].mean())
            if not hist5.empty else "N/A"
        )

        return {
            # Identity
            "name":             info.get("longName", ticker),
            "sector":           info.get("sector", "N/A"),
            "industry":         info.get("industry", "N/A"),
            "country":          info.get("country", "N/A"),
            "exchange":         info.get("exchange", "N/A"),

            # Live price & change
            "currentPrice":     live_price,
            "priceChange":      change,
            "priceChangePct":   f"{change_pct}%" if change_pct != "N/A" else "N/A",
            "previousClose":    prev_close,
            "openPrice":        info.get("regularMarketOpen", "N/A"),
            "dayHigh":          info.get("dayHigh", "N/A"),
            "dayLow":           info.get("dayLow", "N/A"),

            # Range & volume
            "52WeekHigh":       info.get("fiftyTwoWeekHigh", "N/A"),
            "52WeekLow":        info.get("fiftyTwoWeekLow", "N/A"),
            "volume":           info.get("regularMarketVolume", "N/A"),
            "avgVolume":        info.get("averageVolume", "N/A"),
            "avgVolume5d":      avg_volume_5d,

            # Fundamentals
            "marketCap":        info.get("marketCap", "N/A"),
            "peRatio":          info.get("trailingPE", "N/A"),
            "forwardPE":        info.get("forwardPE", "N/A"),
            "pbRatio":          info.get("priceToBook", "N/A"),
            "eps":              info.get("trailingEps", "N/A"),
            "revenueGrowth":    info.get("revenueGrowth", "N/A"),
            "earningsGrowth":   info.get("earningsGrowth", "N/A"),
            "dividendYield":    info.get("dividendYield", "N/A"),
            "beta":             info.get("beta", "N/A"),

            # Analyst consensus
            "analystTarget":    info.get("targetMeanPrice", "N/A"),
            "analystRating":    info.get("recommendationKey", "N/A"),
            "analystCount":     info.get("numberOfAnalystOpinions", "N/A"),

            # Short interest
            "shortRatio":       info.get("shortRatio", "N/A"),
            "shortPctFloat":    info.get("shortPercentOfFloat", "N/A"),

            # Recent price trend (last 5 trading days)
            "recentCloses":     recent_closes,
        }

    except Exception as e:
        return {"error": str(e), "ticker": ticker}
