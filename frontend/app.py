import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

load_dotenv()

from agents.orchestrator import run_full_analysis
from agents.root_cause_explainer import explain_anomaly, answer_question

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="SpendSentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  body { background: #0d1117; color: #e6edf3; }
  .metric-card {
    background: #161b22; border: 1px solid #30363d;
    border-radius: 12px; padding: 20px; text-align: center;
  }
  .anomaly-card {
    background: #161b22; border-left: 4px solid #f85149;
    border-radius: 8px; padding: 16px; margin-bottom: 12px;
  }
  .breach-card {
    background: #161b22; border-left: 4px solid #d29922;
    border-radius: 8px; padding: 16px; margin-bottom: 12px;
  }
  h1 { color: #58a6ff !important; }
  .stButton > button {
    background: #1f6feb; color: white; border: none;
    border-radius: 8px; padding: 10px 24px; font-weight: 600;
  }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛡️ SpendSentinel")
    st.markdown("*AI Cost Intelligence for Government Procurement*")
    st.divider()

    if st.button("▶ Run Full Analysis", use_container_width=True):
        with st.spinner("Fetching GeM data and running agents..."):
            results = run_full_analysis()
            st.session_state["results"] = results
        st.success("✅ Analysis complete!")

    st.divider()
    st.markdown("**Data Source**")
    st.markdown("GeM Portal via data.gov.in")
    st.markdown("**Agents Active**")
    st.markdown("🔴 Anomaly Hunter\n\n🟡 SLA Predictor\n\n🔵 Root Cause AI")

    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if api_key and api_key != "sk-ant-your-key-here":
        st.success("✅ Claude AI connected")
    else:
        st.warning("⚠️ Add API key to .env for AI explanations")

# ── Main ──────────────────────────────────────────────────────────────────────
if "results" not in st.session_state:
    st.markdown("# 🛡️ SpendSentinel")
    st.markdown("### AI Cost Intelligence for India's Government Procurement")
    st.info("👈 Click **Run Full Analysis** in the sidebar to start")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class='metric-card'>
          <h2>₹3L Cr</h2>
          <p>Annual GeM spend monitored</p>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='metric-card'>
          <h2>3 Agents</h2>
          <p>Working in parallel</p>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class='metric-card'>
          <h2>Real Data</h2>
          <p>Live from data.gov.in</p>
        </div>""", unsafe_allow_html=True)
    st.stop()

results = st.session_state["results"]
df = results["df"]
anomalies = results["anomalies"]
breaches = results["breaches"]

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview", "🔴 Anomalies", "⚠️ SLA Breaches", "💬 Ask AI", "📋 Audit Log"
])

# ── Tab 1: Overview ───────────────────────────────────────────────────────────
with tab1:
    st.markdown("## Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Records Analysed", f"{results['record_count']:,}")
    c2.metric("Anomalies Found", len(anomalies), delta="Needs Review", delta_color="inverse")
    c3.metric("Value at Risk", f"₹{results['total_risk']/100000:.1f}L")
    c4.metric("Breach Penalties", f"₹{results['total_penalty']/100000:.1f}L")

    st.divider()
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown("### Spend by Ministry")
        ministry_spend = df.groupby("ministry")["order_value"].sum().reset_index()
        fig = px.bar(ministry_spend.sort_values("order_value", ascending=True),
                     x="order_value", y="ministry", orientation="h",
                     color="order_value", color_continuous_scale="Blues",
                     labels={"order_value": "Total Spend (₹)", "ministry": ""})
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#e6edf3", showlegend=False, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        st.markdown("### Spend by Category")
        cat_spend = df.groupby("category")["order_value"].sum().reset_index()
        fig2 = px.pie(cat_spend, values="order_value", names="category",
                      color_discrete_sequence=px.colors.sequential.Blues_r)
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e6edf3")
        st.plotly_chart(fig2, use_container_width=True)

# ── Tab 2: Anomalies ──────────────────────────────────────────────────────────
with tab2:
    st.markdown(f"## 🔴 {len(anomalies)} Anomalies Detected")
    total_risk = results["total_risk"]
    st.error(f"**Total Value at Risk: ₹{total_risk:,.0f}** ({total_risk/10000000:.2f} Crore)")

    for i, a in enumerate(anomalies):
        with st.expander(f"{a['icon']} {a['type']} — {a['ministry']} | ₹{a['value_at_risk']:,} at risk | Confidence: {a['confidence']}%"):
            col1, col2 = st.columns([2, 1])
            with col1:
                st.markdown(f"**Vendor:** {a['vendor']}")
                st.markdown(f"**Finding:** {a['details']}")
                if a.get("order_ids"):
                    st.markdown(f"**Order IDs:** {', '.join(a['order_ids'])}")
            with col2:
                st.metric("Value at Risk", f"₹{a['value_at_risk']:,}")
                st.metric("Severity", a["severity"])

            if st.button(f"🔍 Get AI Explanation", key=f"explain_{i}"):
                with st.spinner("Claude is analysing..."):
                    explanation = explain_anomaly(a)
                st.markdown("---")
                st.markdown("**AI Analysis:**")
                st.markdown(explanation)

# ── Tab 3: SLA Breaches ───────────────────────────────────────────────────────
with tab3:
    st.markdown(f"## ⚠️ {len(breaches)} Contracts at Breach Risk")
    total_pen = results["total_penalty"]
    st.warning(f"**Estimated Penalties if Unaddressed: ₹{total_pen:,.0f}**")

    for b in breaches:
        color = "#f85149" if b["risk_level"] == "CRITICAL" else "#d29922"
        st.markdown(f"""
        <div class='breach-card'>
          <b>{b['risk_level']} — {b['ministry']}</b><br>
          Vendor: {b['vendor']} | Category: {b['category']}<br>
          Deadline: {b['deadline']} ({b['days_left']} days left) | 
          Completion: {b['completion_pct']}% | 
          Breach Probability: <b>{b['breach_probability']}%</b><br>
          Estimated Penalty: <b>₹{b['estimated_penalty']:,}</b>
        </div>""", unsafe_allow_html=True)

# ── Tab 4: Ask AI ─────────────────────────────────────────────────────────────
with tab4:
    st.markdown("## 💬 Ask SpendSentinel AI")
    st.markdown("Ask anything about the procurement data analysis.")

    context = {
        "anomaly_count": len(anomalies),
        "total_risk": results["total_risk"],
        "breach_count": len(breaches),
        "top_ministry": results["top_ministry"]
    }

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    for msg in st.session_state["chat_history"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    question = st.chat_input("e.g. Which ministry has the highest risk? What should Railways do?")
    if question:
        st.session_state["chat_history"].append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Analysing..."):
                answer = answer_question(question, context)
            st.markdown(answer)
        st.session_state["chat_history"].append({"role": "assistant", "content": answer})

# ── Tab 5: Audit Log ──────────────────────────────────────────────────────────
with tab5:
    st.markdown("## 📋 Full Audit Trail")
    st.markdown("Every agent decision logged with timestamp — full transparency, zero black box.")
    for entry in results["audit_log"]:
        st.markdown(f"`{entry['timestamp']}` **{entry['step']}** — {entry['result']}")
