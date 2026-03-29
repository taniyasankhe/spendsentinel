import pandas as pd
from datetime import datetime


def predict_breaches(df: pd.DataFrame) -> list[dict]:
    predictions = []
    now = datetime.now()

    active = df[
        (df["deadline"] > pd.Timestamp(now)) &
        (df["completion_pct"] < 95)
    ].copy()

    for _, row in active.iterrows():
        days_left = (row["deadline"] - pd.Timestamp(now)).days
        completion = row["completion_pct"]

        # Simple breach probability model
        required_daily_rate = (100 - completion) / max(days_left, 1)
        if days_left <= 0:
            breach_prob = 99
        elif required_daily_rate > 5:
            breach_prob = min(95, int(required_daily_rate * 12))
        elif required_daily_rate > 2:
            breach_prob = min(75, int(required_daily_rate * 15))
        elif completion < 30 and days_left < 60:
            breach_prob = 65
        else:
            breach_prob = max(10, int((100 - completion) / days_left * 5))

        if breach_prob >= 55:
            penalty = round(row["order_value"] * 0.05)  # 5% standard penalty
            predictions.append({
                "order_id": row["order_id"],
                "ministry": row["ministry"],
                "vendor": row["vendor"],
                "category": row["category"],
                "deadline": row["deadline"].strftime("%Y-%m-%d"),
                "days_left": days_left,
                "completion_pct": completion,
                "breach_probability": breach_prob,
                "estimated_penalty": penalty,
                "order_value": row["order_value"],
                "risk_level": "CRITICAL" if breach_prob >= 80 else "HIGH" if breach_prob >= 65 else "MEDIUM"
            })

    predictions.sort(key=lambda x: x["breach_probability"], reverse=True)
    return predictions[:8]
