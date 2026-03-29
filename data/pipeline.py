import os
import json
import requests
import pandas as pd
from datetime import datetime, timedelta
import random

DATAGOV_API_KEY = os.getenv("DATAGOV_API_KEY", "")

DEMO_MINISTRIES = [
    "Ministry of Railways", "Ministry of Defence", "Ministry of Health",
    "Ministry of Education", "Ministry of Road Transport", "Ministry of Agriculture",
    "Ministry of Finance", "Ministry of Home Affairs"
]

DEMO_VENDORS = [
    "Infosys Ltd", "Tata Consultancy Services", "Wipro Ltd", "L&T Construction",
    "BHEL", "ONGC Videsh", "Steel Authority of India", "Hindustan Aeronautics",
    "Reliance Industries", "Adani Enterprises", "Tech Mahindra", "HCL Technologies"
]

DEMO_CATEGORIES = [
    "IT Services", "Construction", "Medical Supplies", "Office Equipment",
    "Vehicles", "Furniture", "Stationery", "Consultancy", "Maintenance", "Security"
]


def fetch_gem_data():
    """Try real GeM API, fall back to demo data if unavailable."""
    if DATAGOV_API_KEY:
        try:
            url = "https://api.data.gov.in/resource/5c2f1561-7935-43d1-a9d5-5b0c3c4b8b4d"
            params = {
                "api-key": DATAGOV_API_KEY,
                "format": "json",
                "limit": 100
            }
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get("records"):
                    return pd.DataFrame(data["records"])
        except Exception:
            pass
    return _generate_demo_data()


def _generate_demo_data():
    """Generate realistic demo data based on real GeM/CAG patterns."""
    random.seed(42)
    records = []
    base_date = datetime.now() - timedelta(days=180)

    for i in range(120):
        ministry = random.choice(DEMO_MINISTRIES)
        vendor = random.choice(DEMO_VENDORS)
        category = random.choice(DEMO_CATEGORIES)
        days_offset = random.randint(0, 180)
        order_date = base_date + timedelta(days=days_offset)

        # Inject anomaly patterns for interesting detections
        if i < 15:
            # Split order pattern: same vendor, same ministry, values just below 2L
            value = random.uniform(190000, 199999)
            ministry = DEMO_MINISTRIES[0]
            vendor = DEMO_VENDORS[0]
        elif i < 25:
            # Price spike: value 3x market rate
            value = random.uniform(800000, 2000000)
        elif i < 35:
            # Vendor concentration
            vendor = DEMO_VENDORS[1]
            value = random.uniform(100000, 500000)
        else:
            value = random.uniform(50000, 1500000)

        deadline = order_date + timedelta(days=random.randint(30, 180))
        completion = random.uniform(0.1, 0.95) if deadline > datetime.now() else 1.0

        records.append({
            "order_id": f"GEM-{2024}-{i+1000}",
            "ministry": ministry,
            "vendor": vendor,
            "category": category,
            "order_value": round(value, 2),
            "order_date": order_date.strftime("%Y-%m-%d"),
            "deadline": deadline.strftime("%Y-%m-%d"),
            "completion_pct": round(completion * 100, 1),
            "state": random.choice(["Delhi", "Maharashtra", "Karnataka", "Tamil Nadu", "UP"]),
        })

    return pd.DataFrame(records)


def load_data():
    df = fetch_gem_data()
    df["order_value"] = pd.to_numeric(df["order_value"], errors="coerce").fillna(0)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["deadline"] = pd.to_datetime(df["deadline"], errors="coerce")
    df["completion_pct"] = pd.to_numeric(df.get("completion_pct", 50), errors="coerce").fillna(50)
    return df
