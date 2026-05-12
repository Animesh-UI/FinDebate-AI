from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

from tools.market_tools import get_stock_info


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def bull_analysis(ticker):

    try:

        info = get_stock_info(ticker)

        prompt = f"""
        You are a bullish investment analyst.

        Analyze why {ticker} is a strong investment opportunity.

        Stock Information:
        {info}

        Include:
        - Growth opportunities
        - Positive indicators
        - Revenue or market expansion potential
        - Competitive advantages
        - Future outlook
        - Confidence score
        - Final bullish conclusion
        """

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Bull Agent Error: {str(e)}"