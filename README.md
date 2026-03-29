# 🛡️ SpendSentinel
### AI Cost Intelligence for India's Government Procurement

Multi-agent AI system that detects anomalies in real GeM procurement data.

## Setup (5 minutes)

```bash
cd spendsentinel
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your API keys to .env
streamlit run frontend/app.py
```

## API Keys Needed
1. **Anthropic** — console.anthropic.com → API Keys
2. **data.gov.in** — data.gov.in/user/register (free)

## What It Does
- 🔴 Detects split orders, price spikes, vendor concentration
- ⚠️ Predicts SLA breach probability with penalty estimates  
- 💬 Explains every finding in plain English via Claude AI
- 📋 Full audit trail — every agent decision logged
