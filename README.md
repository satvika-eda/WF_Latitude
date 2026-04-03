# Latitude

**Trust intelligence for every interaction.**

Latitude is a banker-facing AI dashboard for Wells Fargo that detects customers experiencing financial friction and generates a prepared Banker Brief — giving human bankers the context, empathy cues, and policy-matched options they need to make a proactive, high-quality call.

The AI does the preparation. The human owns the relationship.

---

## What It Does

Latitude watches transaction patterns across the last 90 days, identifies moments where a customer's real life is colliding with bank policy, and classifies the situation using a trained ML model. It then matches the friction type to available policy options, generates a plain-English situation summary, and prepares tone guidance so the banker can open the call with confidence.

**Friction types detected:**
- Timing Mismatch — payroll arriving late relative to autopayments
- Income Disruption — gap or drop in payroll deposits
- Expense Spike — sudden large unexpected expense (e.g. medical)
- Chronic Overdraft Risk — repeated near-zero balance at autopay time
- Fee Accumulation — multiple fees in a short window
- Medical Financial Stress — escalating medical spend with declining balance

**Severity levels:** Critical · High · Medium · Low

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 · TypeScript · Tailwind CSS |
| Routing | React Router v6 |
| Data fetching | TanStack Query v5 |
| Charts | Recharts |
| Backend | FastAPI · Python |
| ML model | scikit-learn Random Forest |

---

## Project Structure

```
WF_Latitude/
├── backend/
│   ├── main.py          # FastAPI app — all API endpoints
│   ├── models.py        # Pydantic data models
│   ├── data.py          # 8 customers, 379 transactions, friction events, briefs
│   ├── ml_model.py      # ML pipeline — trains on startup, prints accuracy
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Dashboard.tsx          # Friction event table + metric cards
│       │   ├── BankerBrief.tsx        # Two-panel brief view
│       │   └── TransactionTimeline.tsx # 90-day chart + transaction list
│       ├── components/
│       │   ├── Header.tsx
│       │   └── Badges.tsx
│       ├── api/index.ts   # React Query hooks
│       └── types.ts       # TypeScript interfaces
└── start.sh               # Starts both servers
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+

### 1. Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

The backend starts on **http://localhost:8001**. On startup it trains the ML classifier and prints the classification report to stdout.

### 2. Frontend setup

```bash
cd frontend
npm install
npm run dev
```

The frontend starts on **http://localhost:5173** (or 5174 if 5173 is in use).

### One-command start

```bash
./start.sh
```

Starts both servers. Press `Ctrl+C` to stop.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/customers` | List all 8 customers |
| GET | `/api/customers/{id}` | Customer detail |
| GET | `/api/customers/{id}/transactions` | Last 90 days of transactions |
| GET | `/api/friction-events` | All active events, sorted by severity |
| GET | `/api/friction-events/{id}` | Single friction event |
| GET | `/api/briefs/{friction_event_id}` | Full banker brief |
| POST | `/api/briefs/{id}/actions` | Log a banker action |
| GET | `/api/dashboard/stats` | Aggregate dashboard metrics |
| POST | `/api/classify` | Re-run ML classifier on a feature set |

Interactive API docs: **http://localhost:8001/docs**

### Logging a banker action

```bash
curl -X POST http://localhost:8001/api/briefs/fe_001/actions \
  -H "Content-Type: application/json" \
  -d '{"action": "option_selected", "option_id": "opt_fee_waiver", "banker_name": "Sarah Chen"}'
```

Supported actions: `contacted` · `option_selected` · `escalated` · `dismissed`

---

## Demo Scenarios

Two paths cover the full Latitude workflow in under 3 minutes.

### Demo 1 — Maria Santos (Timing Mismatch, High)

1. Open the dashboard — Maria appears as the third row, severity **High**
2. Click **View Brief**
3. Read the situation summary: payroll arrived 3 days late, rent due tomorrow, $580 shortfall
4. Review the 3 signal evidence bars showing relative contribution
5. Read the suggested opening line — click **Copy** to grab it
6. Select **Proactive Fee Waiver** → watch the audit log update in real time
7. Click **View Transaction History** to see the annotated 90-day chart

### Demo 2 — James Okafor (Income Disruption, Critical)

1. On the dashboard, James appears first — severity **Critical**
2. Open his brief — notice how the tone guidance changes: relationship-first language, no mention of "risk"
3. All 4 policy options are eligible including the Premier Hardship Plan
4. Click **Escalate to Manager** → audit log captures the escalation with timestamp
5. Note the difference in severity framing vs. Maria's brief

---

## The 8 Customers

| Customer | Age | Segment | Friction Type | Severity |
|---|---|---|---|---|
| Maria Santos | 31 | Retail | Timing Mismatch | High |
| James Okafor | 45 | Premier | Income Disruption | **Critical** |
| Priya Mehta | 28 | Retail | Expense Spike | Medium |
| Robert Tan | 62 | Premier | Medical Financial Stress | High |
| Aisha Williams | 34 | Retail | Fee Accumulation | **Critical** |
| Carlos Rivera | 39 | Small Business | Timing Mismatch | High |
| Emily Chen | 26 | Retail | Chronic Overdraft Risk | Medium |
| David Park | 51 | Premier | Income Disruption | Low *(proactive)* |

---

## ML Model

The friction classifier is a Random Forest trained on 500 synthetic labeled examples (83 per class) using 10 engineered features:

| Feature | Description |
|---|---|
| `income_timing_variance` | Std dev of days between payroll deposits |
| `income_amount_variance` | Coefficient of variation of payroll amounts |
| `days_since_last_payroll` | Days since most recent income deposit |
| `days_until_next_autopay` | Days until next scheduled large autopayment |
| `projected_balance_at_autopay` | Estimated balance when autopay hits (can be negative) |
| `overdraft_risk_score` | 0–1 composite risk score |
| `fees_last_30_days` | Count of fee transactions in 30 days |
| `medical_spend_spike` | Recent medical spend / 90-day average |
| `balance_trajectory_slope` | $/day change in balance over 30 days |
| `account_age_years` | Account age in years |

Typical accuracy: **93%** across all 6 classes. Full classification report prints to console on every server startup.
