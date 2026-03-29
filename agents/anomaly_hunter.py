import pandas as pd
from datetime import datetime, timedelta


def detect_anomalies(df: pd.DataFrame) -> list[dict]:
    anomalies = []

    # 1. Split order detection — same vendor+ministry, values just below 2L threshold
    threshold = 200000
    df_sub = df[df["order_value"] < threshold].copy()
    grouped = df_sub.groupby(["ministry", "vendor"])
    for (ministry, vendor), group in grouped:
        if len(group) >= 4:
            total = group["order_value"].sum()
            anomalies.append({
                "type": "Split Order Pattern",
                "severity": "HIGH",
                "ministry": ministry,
                "vendor": vendor,
                "details": f"{len(group)} orders all below ₹2L approval threshold",
                "value_at_risk": round(total),
                "order_ids": group["order_id"].tolist()[:5],
                "confidence": 87,
                "icon": "🔴"
            })

    # 2. Price spike — vendor value > 2.5x category median
    cat_median = df.groupby("category")["order_value"].median()
    for _, row in df.iterrows():
        median = cat_median.get(row["category"], 0)
        if median > 0 and row["order_value"] > median * 2.5 and row["order_value"] > 500000:
            anomalies.append({
                "type": "Price Spike",
                "severity": "MEDIUM",
                "ministry": row["ministry"],
                "vendor": row["vendor"],
                "details": f"Order value ₹{row['order_value']:,.0f} is {row['order_value']/median:.1f}x category median",
                "value_at_risk": round(row["order_value"] - median),
                "order_ids": [row["order_id"]],
                "confidence": 74,
                "icon": "🟡"
            })

    # 3. Vendor concentration — single vendor > 40% of ministry spend
    ministry_total = df.groupby("ministry")["order_value"].sum()
    vendor_ministry = df.groupby(["ministry", "vendor"])["order_value"].sum().reset_index()
    for _, row in vendor_ministry.iterrows():
        total = ministry_total.get(row["ministry"], 1)
        pct = row["order_value"] / total * 100
        if pct > 40 and row["order_value"] > 1000000:
            anomalies.append({
                "type": "Vendor Concentration",
                "severity": "MEDIUM",
                "ministry": row["ministry"],
                "vendor": row["vendor"],
                "details": f"Vendor holds {pct:.1f}% of ministry spend — single-source risk",
                "value_at_risk": round(row["order_value"] * 0.3),
                "order_ids": [],
                "confidence": 68,
                "icon": "🟡"
            })

    # Deduplicate and sort by value
    seen = set()
    unique = []
    for a in anomalies:
        key = f"{a['type']}-{a['ministry']}-{a['vendor']}"
        if key not in seen:
            seen.add(key)
            unique.append(a)

    unique.sort(key=lambda x: x["value_at_risk"], reverse=True)
    return unique[:10]
