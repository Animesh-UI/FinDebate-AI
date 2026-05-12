from flask import Flask, render_template, request, jsonify
from utils.debate_engine import run_debate
from dotenv import load_dotenv
import yfinance as yf
import plotly
import plotly.graph_objs as go
import json

load_dotenv()

app = Flask(__name__)


# ── Helpers ───────────────────────────────────────────────────────────────────

MARKET_OVERVIEW_TICKERS = {
    "Indices":  ["^GSPC", "^DJI", "^IXIC", "^RUT"],
    "Big Tech": ["AAPL", "MSFT", "GOOGL", "NVDA", "META"],
    "Crypto-ETF": ["IBIT", "FBTC"],
}


def _safe_price(ticker_str: str) -> dict:
    try:
        t = yf.Ticker(ticker_str)
        info = t.info
        price = info.get("regularMarketPrice") or info.get("currentPrice") or info.get("previousClose")
        prev  = info.get("regularMarketPreviousClose") or info.get("previousClose")
        chg   = round(price - prev, 2) if (price and prev) else None
        pct   = round((chg / prev) * 100, 2) if (chg is not None and prev) else None
        return {
            "ticker": ticker_str,
            "name": info.get("shortName", ticker_str),
            "price": price,
            "change": chg,
            "changePct": pct,
        }
    except Exception as e:
        return {"ticker": ticker_str, "error": str(e)}


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/market-overview', methods=['GET'])
def market_overview():
    """
    Returns live prices for indices + key stocks.
    Called by the frontend on page load for the market ticker bar.
    """
    result = {}
    for group, tickers in MARKET_OVERVIEW_TICKERS.items():
        result[group] = [_safe_price(t) for t in tickers]
    return jsonify(result)


@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        ticker = request.form['ticker'].upper().strip()

        if not ticker:
            return jsonify({'error': 'Ticker symbol is required'})

        print(f'Running debate for: {ticker}')
        result = run_debate(ticker)

        stock = yf.Ticker(ticker)
        hist  = stock.history(period='6mo')

        if hist.empty:
            return jsonify({'error': 'Invalid ticker or no stock data found'})

        # ── Candlestick chart (richer than a plain line) ──────────────────────
        fig = go.Figure()

        fig.add_trace(go.Candlestick(
            x=hist.index,
            open=hist['Open'],
            high=hist['High'],
            low=hist['Low'],
            close=hist['Close'],
            name='OHLC',
            increasing_line_color='#26a641',
            decreasing_line_color='#e03131',
        ))

        # 50-day MA overlay
        ma50 = hist['Close'].rolling(50).mean()
        fig.add_trace(go.Scatter(
            x=hist.index, y=ma50,
            mode='lines', name='MA50',
            line=dict(color='#339af0', width=1.5, dash='dot')
        ))

        # Volume bars
        fig.add_trace(go.Bar(
            x=hist.index, y=hist['Volume'],
            name='Volume',
            marker_color='rgba(100,100,180,0.3)',
            yaxis='y2'
        ))

        fig.update_layout(
            title=f'{ticker} — 6-Month Chart',
            xaxis_title='Date',
            yaxis_title='Price (USD)',
            yaxis2=dict(title='Volume', overlaying='y', side='right', showgrid=False),
            template='plotly_white',
            legend=dict(orientation='h', y=1.02),
            xaxis_rangeslider_visible=False,
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

        print('Debate completed successfully')
        return jsonify({'result': result, 'graphJSON': graphJSON})

    except Exception as e:
        print(f'ERROR: {str(e)}')
        return jsonify({'error': str(e)})


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
