from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

from tools.sentiment_tools import analyze_sentiment


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def sentiment_analysis(ticker):

    try:

        sentiment = analyze_sentiment(ticker)

        prompt = f"""
        You are a professional financial news
        and market sentiment analyst.

        Analyze the following sentiment data
        for stock ticker: {ticker}

        Sentiment Data:
        {sentiment}

        Your analysis should include:

        1. Investor Mood
           - Bullish or bearish psychology
           - Retail vs institutional sentiment

        2. Market Psychology
           - Confidence levels
           - Speculative behavior
           - Momentum perception

        3. Fear vs Greed Analysis
           - Emotional market condition
           - Risk appetite

        4. Public Confidence
           - Media and public perception
           - Long-term trust

        5. Sentiment Impact
           - Potential effect on stock movement
           - Short-term vs long-term implications

        6. Final Sentiment Summary
           - Overall sentiment:
             POSITIVE / NEUTRAL / NEGATIVE
        """

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Sentiment Agent Error: {str(e)}"