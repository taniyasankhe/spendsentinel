import json
import os
from datetime import datetime
from data.pipeline import load_data
from agents.anomaly_hunter import detect_anomalies
from agents.sla_predictor import predict_breaches

LOG_PATH = "demo/audit_log.json"


def run_full_analysis():
    log = []

    def log_step(step, result_summary):
        entry = {"timestamp": datetime.now().isoformat(), "step": step, "result": result_summary}
        log.append(entry)

    log_step("DATA_FETCH", "Loading GeM procurement data from data.gov.in API (with demo fallback)")
    df = load_data()
    log_step("DATA_LOADED", f"{len(df)} procurement records loaded across {df['ministry'].nunique()} ministries")

    log_step("ANOMALY_SCAN", "Running anomaly detection — split orders, price spikes, vendor concentration")
    anomalies = detect_anomalies(df)
    total_risk = sum(a["value_at_risk"] for a in anomalies)
    log_step("ANOMALIES_FOUND", f"{len(anomalies)} anomalies detected. Total value at risk: ₹{total_risk:,}")

    log_step("SLA_SCAN", "Running SLA breach prediction on active contracts")
    breaches = predict_breaches(df)
    total_penalty = sum(b["estimated_penalty"] for b in breaches)
    log_step("BREACHES_FOUND", f"{len(breaches)} contracts at breach risk. Estimated penalties: ₹{total_penalty:,}")

    # Save audit log
    os.makedirs("demo", exist_ok=True)
    with open(LOG_PATH, "w") as f:
        json.dump(log, f, indent=2)

    return {
        "df": df,
        "anomalies": anomalies,
        "breaches": breaches,
        "audit_log": log,
        "total_risk": total_risk,
        "total_penalty": total_penalty,
        "record_count": len(df),
        "ministry_count": df["ministry"].nunique(),
        "top_ministry": df.groupby("ministry")["order_value"].sum().idxmax() if len(df) > 0 else "N/A"
    }
