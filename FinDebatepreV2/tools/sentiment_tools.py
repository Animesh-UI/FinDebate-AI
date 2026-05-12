"""
Real-time sentiment data using:
1. CNN Fear & Greed Index via alternative.me (free, no key)
2. Yahoo Finance recent news headlines via yfinance
3. TextBlob NLP on headlines for polarity scoring
4. Alpha Vantage News Sentiment (free tier, optional key)
"""

import requests
import yfinance as yf
from textblob import TextBlob
import os


# ── 1. CNN Fear & Greed via alternative.me (completely free, no key) ─────────
def get_fear_greed_index():
    try:
        url = "https://api.alternative.me/fng/?limit=1"
        resp = requests.get(url, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        entry = data["data"][0]
        score = int(entry["value"])
        label = entry["value_classification"]
        return {"score": score, "label": label}
    except Exception as e:
        return {"score": 50, "label": "Neutral", "error": str(e)}


# ── 2. Recent news headlines + TextBlob sentiment for a given ticker ──────────
def get_news_sentiment(ticker: str):
    try:
        stock = yf.Ticker(ticker)
        news = stock.news or []

        if not news:
            return {"headline_count": 0, "average_polarity": 0.0, "mood": "Neutral", "headlines": []}

        headlines = []
        polarities = []
        for item in news[:10]:
            title = item.get("content", {}).get("title") or item.get("title", "")
            if not title:
                continue
            blob = TextBlob(title)
            pol = blob.sentiment.polarity
            headlines.append({"title": title, "polarity": round(pol, 3)})
            polarities.append(pol)

        avg = sum(polarities) / len(polarities) if polarities else 0.0
        mood = "Positive" if avg > 0.1 else ("Negative" if avg < -0.1 else "Neutral")

        return {
            "headline_count": len(headlines),
            "average_polarity": round(avg, 3),
            "mood": mood,
            "headlines": headlines[:5]
        }
    except Exception as e:
        return {"headline_count": 0, "average_polarity": 0.0, "mood": "Neutral", "error": str(e)}


# ── 3. Alpha Vantage News Sentiment (free – add key to .env for full access) ──
def get_alphavantage_sentiment(ticker: str):
    api_key = os.getenv("ALPHA_VANTAGE_KEY", "demo")
    try:
        url = (
            f"https://www.alphavantage.co/query"
            f"?function=NEWS_SENTIMENT&tickers={ticker}&limit=5&apikey={api_key}"
        )
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        feed = data.get("feed", [])
        if not feed:
            return None
        scores = []
        for article in feed[:5]:
            for ts in article.get("ticker_sentiment", []):
                if ts.get("ticker") == ticker:
                    try:
                        scores.append(float(ts["ticker_sentiment_score"]))
                    except (ValueError, KeyError):
                        pass
        if not scores:
            return None
        avg = sum(scores) / len(scores)
        label = "Bullish" if avg > 0.15 else ("Bearish" if avg < -0.15 else "Neutral")
        return {"avg_sentiment_score": round(avg, 4), "label": label, "articles_analyzed": len(feed)}
    except Exception:
        return None


# ── Public function used by sentiment_agent.py ────────────────────────────────
def analyze_sentiment(ticker: str = "MARKET"):
    """
    Returns a rich real-time sentiment string combining:
    - CNN Fear & Greed Index (alternative.me, free)
    - Yahoo Finance headlines + TextBlob NLP
    - Alpha Vantage news sentiment (optional free key)
    """
    fg = get_fear_greed_index()
    news = get_news_sentiment(ticker)
    av = get_alphavantage_sentiment(ticker)

    lines = [
        "=== REAL-TIME MARKET SENTIMENT DATA ===",
        "",
        "[Fear & Greed Index]",
        f"  Score : {fg['score']}/100",
        f"  Label : {fg['label']}",
        "",
        f"[Yahoo Finance Headlines for {ticker}]",
        f"  Articles scanned : {news['headline_count']}",
        f"  Avg NLP polarity : {news['average_polarity']} (range -1 to +1)",
        f"  Overall mood     : {news['mood']}",
    ]
    for h in news.get("headlines", []):
        lines.append(f"    • [{h['polarity']:+.2f}] {h['title']}")

    if av:
        lines += [
            "",
            f"[Alpha Vantage News Sentiment for {ticker}]",
            f"  Avg score         : {av['avg_sentiment_score']}",
            f"  Label             : {av['label']}",
            f"  Articles analyzed : {av['articles_analyzed']}",
        ]
    else:
        lines += [
            "",
            "[Alpha Vantage] Add ALPHA_VANTAGE_KEY to .env for enhanced news sentiment"
        ]

    return "\n".join(lines)
