from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

from tools.market_tools import get_stock_info


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def bear_analysis(ticker):

    try:

        info = get_stock_info(ticker)

        prompt = f"""
        You are a bearish financial analyst.

        Explain risks and weaknesses of investing in {ticker}.

        Stock Information:
        {info}

        Include:
        - Major risk factors
        - Weaknesses
        - Economic concerns
        - Valuation concerns
        - Competition threats
        - Final bearish conclusion
        """

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Bear Agent Error: {str(e)}"