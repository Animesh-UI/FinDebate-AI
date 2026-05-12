from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq


llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.5
)


def moderator_analysis(ticker, bull, bear, quant, sentiment, risk):

    try:

        prompt = f"""
You are a senior hedge fund investment committee moderator.

Analyze all agent opinions for stock ticker: {ticker}

========================
BULL ANALYSIS
========================
{bull}

========================
BEAR ANALYSIS
========================
{bear}

========================
QUANT ANALYSIS
========================
{quant}

========================
SENTIMENT ANALYSIS
========================
{sentiment}

========================
RISK ANALYSIS
========================
{risk}

IMPORTANT RULES:
- Keep response under 350 words
- Use concise professional language
- Avoid repetition
- Give institutional-style output
- Use markdown formatting

OUTPUT FORMAT:

# Final Verdict

Recommendation: BUY / HOLD / SELL

Confidence Score: X/10

---

# Bullish Signals
- point 1
- point 2
- point 3

# Bearish Signals
- point 1
- point 2
- point 3

# Quantitative View
- RSI interpretation
- Trend direction
- Momentum summary

# Market Sentiment
- Investor mood
- Fear vs greed status

# Risk Level
LOW / MEDIUM / HIGH

# Suggested Allocation
X% of portfolio

# Final Summary
2-3 sentence investment conclusion only.
"""

        response = llm.invoke(prompt)

        return response.content

    except Exception as e:

        return f"Moderator Agent Error: {str(e)}"