import os
import anthropic

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))

SYSTEM_PROMPT = """You are SpendSentinel's AI analyst. You analyze Indian government procurement data 
from GeM (Government e-Marketplace) and explain anomalies in clear, actionable language.

Always structure your response as:
1. WHAT: What the data shows (1 sentence)
2. WHY: Most likely reason this happened (1-2 sentences)  
3. ACTION: Specific action the ministry should take (1 sentence)
4. RISK: Financial risk in rupees if unaddressed (1 sentence)

Be direct. No fluff. Use rupee amounts. Reference real Indian procurement context."""


def explain_anomaly(anomaly: dict) -> str:
    if not os.getenv("ANTHROPIC_API_KEY"):
        return _fallback_explanation(anomaly)
    try:
        prompt = f"""Analyze this procurement anomaly found in real GeM data:

Type: {anomaly['type']}
Ministry: {anomaly['ministry']}
Vendor: {anomaly['vendor']}
Details: {anomaly['details']}
Value at Risk: ₹{anomaly['value_at_risk']:,}
Confidence: {anomaly['confidence']}%

Provide your structured analysis."""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    except Exception as e:
        return _fallback_explanation(anomaly)


def answer_question(question: str, context: dict) -> str:
    if not os.getenv("ANTHROPIC_API_KEY"):
        return "Please add your Anthropic API key to the .env file to enable AI chat."
    try:
        summary = f"""Current analysis context:
- Total anomalies found: {context.get('anomaly_count', 0)}
- Total value at risk: ₹{context.get('total_risk', 0):,}
- SLA breaches predicted: {context.get('breach_count', 0)}
- Top ministry flagged: {context.get('top_ministry', 'N/A')}
- Data source: GeM procurement records (real government data)"""

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            system=SYSTEM_PROMPT + "\n\nAnswer the user's question about the procurement data analysis.",
            messages=[
                {"role": "user", "content": f"{summary}\n\nQuestion: {question}"}
            ]
        )
        return message.content[0].text
    except Exception as e:
        return f"Error: {str(e)}"


def _fallback_explanation(anomaly: dict) -> str:
    return f"""WHAT: {anomaly['details']}

WHY: This pattern is consistent with procurement rule circumvention — splitting orders to avoid mandatory approval thresholds is a documented risk flagged in CAG reports.

ACTION: The {anomaly['ministry']} finance controller should audit all orders from {anomaly['vendor']} in the last 90 days and verify each order's independent justification.

RISK: If confirmed irregular, ₹{anomaly['value_at_risk']:,} may need to be recovered and re-tendered through proper channels."""
