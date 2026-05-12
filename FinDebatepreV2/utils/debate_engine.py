from agents.bull_agent import bull_analysis
from agents.bear_agent import bear_analysis
from agents.quant_agent import quant_analysis
from agents.sentiment_agent import sentiment_analysis
from agents.risk_agent import risk_analysis
from agents.moderator_agent import moderator_analysis


def run_debate(ticker):

    try:

        bull = bull_analysis(ticker)

    except Exception as e:
        bull = f"Error in Bull Agent: {str(e)}"

    try:

        bear = bear_analysis(ticker)

    except Exception as e:
        bear = f"Error in Bear Agent: {str(e)}"

    try:

        quant = quant_analysis(ticker)

    except Exception as e:
        quant = f"Error in Quant Agent: {str(e)}"

    try:

        sentiment = sentiment_analysis(ticker)

    except Exception as e:
        sentiment = f"Error in Sentiment Agent: {str(e)}"

    try:

        risk = risk_analysis(ticker)

    except Exception as e:
        risk = f"Error in Risk Agent: {str(e)}"

    try:

        moderator = moderator_analysis(
            ticker,
            bull,
            bear,
            quant,
            sentiment,
            risk
        )

    except Exception as e:

        moderator = f"Error in Moderator Agent: {str(e)}"

    return {
        "bull": bull,
        "bear": bear,
        "quant": quant,
        "sentiment": sentiment,
        "risk": risk,
        "moderator": moderator
    }