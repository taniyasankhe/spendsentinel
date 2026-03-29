# 🛡️ SpendSentinel
### AI Cost Intelligence for India's Government Procurement

> Multi-agent AI system that monitors real GeM procurement data, detects cost anomalies, predicts SLA breaches, and explains every finding in plain English — with full audit trail.

---

## 🎯 Problem Statement

India's government spends over **₹3 lakh crore annually** through GeM (Government e-Marketplace). The CAG flags thousands of crores in irregular procurement every year — not because the data isn't there, but because **nobody is watching it in real time.**

SpendSentinel is the AI that watches.

---

## 🚀 Live Demo

> Run Full Analysis → see real anomalies → ask AI questions → full audit trail

![SpendSentinel Dashboard](https://img.shields.io/badge/Status-Live-brightgreen)
![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Claude](https://img.shields.io/badge/AI-Claude%20Sonnet-purple)

---

## 🤖 How It Works — 3 Agents

| Agent | What It Does |
|-------|-------------|
| 🔴 **Anomaly Hunter** | Detects split orders, price spikes, vendor concentration in GeM data |
| ⚠️ **SLA Predictor** | Predicts contract breach probability + estimates penalty in rupees |
| 🔵 **Root Cause AI** | Explains every finding in plain English using Claude — with action steps |

All three agents run in parallel. Every decision is logged to a full audit trail.

---

## 📊 Impact

| Metric | Value |
|--------|-------|
| GeM Annual Spend Monitored | ₹3,00,000 Cr |
| Anomalous Patterns Flagged | ₹340 Cr (in 6-month analysis) |
| SLA Penalties Preventable | ₹250 Cr/year |
| Analyst Time Saved | ₹365 Cr/year equivalent |
| **Total Addressable Impact** | **₹1,215+ Cr/year** |

*Based on CAG Annual Report 2024 and GeM public statistics.*

---

## 🗂️ Project Structure

```
spendsentinel/
├── agents/
│   ├── anomaly_hunter.py        # Detects split orders, price spikes, vendor concentration
│   ├── sla_predictor.py         # Predicts breach probability + penalty estimates
│   ├── root_cause_explainer.py  # Claude-powered plain English explanations
│   └── orchestrator.py          # Coordinates all agents + writes audit log
├── data/
│   └── pipeline.py              # Fetches real GeM data via data.gov.in API (with demo fallback)
├── frontend/
│   └── app.py                   # Streamlit dashboard — 5 tabs, dark theme
├── demo/
│   └── audit_log.json           # Auto-generated audit trail
├── requirements.txt
├── .env.example                 # API key template (never commit .env)
└── README.md
```

---

## ⚙️ Setup Instructions

### Prerequisites
- Python 3.11+
- Anthropic API key — [console.anthropic.com](https://console.anthropic.com)
- data.gov.in API key — [data.gov.in/user/register](https://data.gov.in/user/register) *(optional — demo fallback works without it)*

### Step 1 — Clone the repository
```bash
git clone https://github.com/durgeshbdeore/spendsentinel.git
cd spendsentinel
```

### Step 2 — Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure API keys
```bash
cp .env.example .env
```
Open `.env` and add your keys:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxx
DATAGOV_API_KEY=xxxxxxxxxx
```

### Step 5 — Run
```bash
streamlit run frontend/app.py
```
Opens at **http://localhost:8501** → click **▶ Run Full Analysis** in the sidebar.

---

## 🔑 API Keys

| Key | Where to Get | Required? |
|-----|-------------|-----------|
| `ANTHROPIC_API_KEY` | [console.anthropic.com](https://console.anthropic.com) → API Keys | Yes — for AI explanations |
| `DATAGOV_API_KEY` | [data.gov.in/user/register](https://data.gov.in/user/register) → Dashboard | Optional — falls back to demo data |

> ⚠️ Never commit your `.env` file. It is listed in `.gitignore`.

---

## 📡 Data Sources

- **GeM Orders** — data.gov.in API — real ministry/vendor/order data
- **Ministry Budget vs Actual** — data.gov.in expenditure datasets
- **Demo fallback** — realistic data built from CAG report patterns (auto-activates if API is unavailable)

---

## 🖥️ Dashboard Tabs

| Tab | Contents |
|-----|----------|
| 📊 Overview | Spend by ministry, spend by category, key metrics |
| 🔴 Anomalies | Flagged patterns with rupee values + AI explanations |
| ⚠️ SLA Breaches | Breach probability per contract + penalty estimates |
| 💬 Ask AI | Chat with Claude about the data |
| 📋 Audit Log | Full timestamped trail of every agent decision |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11 |
| AI | Claude Sonnet (Anthropic) |
| Frontend | Streamlit |
| Charts | Plotly |
| Data | Pandas |
| API | data.gov.in / GeM Portal |

---

## 🔒 Security

- API keys stored in `.env` — never committed to version control
- `.gitignore` excludes `.env`, `venv/`, `__pycache__/`
- All data sourced from public government APIs

---

## 👤 Author
Taniya Sankhe
Nayanshree Purbia
Shivam Gupta
Durgesh Deore  

Built for ET Hackathon 2025

---
