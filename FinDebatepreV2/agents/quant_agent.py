from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

from tools.indicators import get_technical_indicators


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def quant_analysis(ticker):

    try:

        indicators = get_technical_indicators(ticker)

        prompt = f"""
        You are a professional quantitative analyst.

        Analyze the following technical indicators
        for stock ticker: {ticker}

        Technical Indicators:
        {indicators}

        Provide analysis for:

        1. RSI Condition
           - Overbought or oversold
           - Momentum interpretation

        2. Moving Average Analysis
           - MA50 trend
           - MA200 trend
           - Golden cross or death cross possibility

        3. Trend Strength
           - Bullish/Bearish momentum
           - Market direction

        4. Technical Outlook
           - Short-term outlook
           - Long-term outlook

        5. Trading Recommendation
           - Buy/Hold/Sell
           - Entry or caution signals

        6. Final Quantitative Summary
        """

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Quant Agent Error: {str(e)}"