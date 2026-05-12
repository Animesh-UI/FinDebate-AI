from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def risk_analysis(ticker):

    try:

        prompt = f"""
        You are a professional risk management expert.

        Analyze the investment risks associated with {ticker}.

        Your analysis should include:

        1. Volatility Risk
           - Price fluctuations
           - Historical instability
           - Market uncertainty

        2. Sector Risk
           - Industry competition
           - Sector-wide challenges
           - Technological disruption

        3. Economic Risk
           - Inflation impact
           - Interest rate sensitivity
           - Global macroeconomic risks

        4. Financial Risk
           - Debt concerns
           - Cash flow stability
           - Profitability concerns

        5. Investment Allocation
           - Suggested portfolio allocation percentage
           - Conservative vs aggressive positioning

        6. Stop Loss Recommendation
           - Suggested stop loss strategy
           - Downside protection

        7. Final Risk Summary
           - Overall risk level:
             LOW / MEDIUM / HIGH
        """

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Risk Agent Error: {str(e)}"