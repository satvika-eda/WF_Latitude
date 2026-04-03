"""
Latitude — Wells Fargo Banker AI Dashboard
FastAPI backend with ML friction classification
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from datetime import datetime
import copy

from models import (
    Customer, Transaction, FrictionEvent, BankerBrief,
    Signal, ToneGuidance, PolicyOption, AuditEntry, ActionRequest, DashboardStats,
)
from data import CUSTOMERS, CUSTOMERS_BY_ID, TRANSACTIONS, FRICTION_EVENTS, FRICTION_EVENTS_BY_ID, BRIEFS_RAW
from ml_model import train_model, classify_friction

app = FastAPI(title="Latitude API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory audit log storage for live updates
_audit_logs: dict[str, list] = {}
_action_selections: dict[str, str] = {}  # brief_id -> selected option_id


@app.on_event("startup")
async def startup_event():
    """Train the ML model on startup."""
    train_model()
    # Pre-populate audit logs from static data
    for fe_id, brief_raw in BRIEFS_RAW.items():
        _audit_logs[brief_raw["id"]] = copy.deepcopy(brief_raw["audit_log"])


# ---------------------------------------------------------------------------
# Customers
# ---------------------------------------------------------------------------

@app.get("/api/customers", response_model=List[Customer])
async def list_customers():
    return [Customer(**c) for c in CUSTOMERS]


@app.get("/api/customers/{customer_id}", response_model=Customer)
async def get_customer(customer_id: str):
    if customer_id not in CUSTOMERS_BY_ID:
        raise HTTPException(status_code=404, detail="Customer not found")
    return Customer(**CUSTOMERS_BY_ID[customer_id])


@app.get("/api/customers/{customer_id}/transactions", response_model=List[Transaction])
async def get_customer_transactions(customer_id: str):
    if customer_id not in CUSTOMERS_BY_ID:
        raise HTTPException(status_code=404, detail="Customer not found")
    txs = TRANSACTIONS.get(customer_id, [])
    return [Transaction(**t) for t in txs]


# ---------------------------------------------------------------------------
# Friction Events
# ---------------------------------------------------------------------------

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


@app.get("/api/friction-events", response_model=List[FrictionEvent])
async def list_friction_events(status: str = None):
    events = list(FRICTION_EVENTS)
    if status and status != "all":
        if status == "critical":
            events = [e for e in events if e["severity"] == "critical"]
        elif status == "pending":
            events = [e for e in events if e["status"] == "pending"]
        elif status == "in_progress":
            events = [e for e in events if e["status"] == "in_progress"]
    events.sort(key=lambda e: SEVERITY_ORDER.get(e["severity"], 99))
    return [FrictionEvent(**e) for e in events]


@app.get("/api/friction-events/{event_id}", response_model=FrictionEvent)
async def get_friction_event(event_id: str):
    if event_id not in FRICTION_EVENTS_BY_ID:
        raise HTTPException(status_code=404, detail="Friction event not found")
    return FrictionEvent(**FRICTION_EVENTS_BY_ID[event_id])


# ---------------------------------------------------------------------------
# ML Classification endpoint (live re-classification)
# ---------------------------------------------------------------------------

@app.post("/api/classify")
async def classify_features(features: dict):
    """Re-run the ML classifier on a given feature set."""
    try:
        friction_type, confidence, probabilities = classify_friction(features)
        return {
            "friction_type": friction_type,
            "confidence": confidence,
            "probabilities": probabilities,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------------------------------------------------------------------------
# Banker Briefs
# ---------------------------------------------------------------------------

def _build_brief(brief_raw: dict, brief_id: str) -> BankerBrief:
    audit_log = _audit_logs.get(brief_id, brief_raw.get("audit_log", []))
    selected_option = _action_selections.get(brief_id)

    policy_options = []
    for opt in brief_raw["policy_options"]:
        opt_copy = dict(opt)
        policy_options.append(PolicyOption(**opt_copy))

    return BankerBrief(
        id=brief_id,
        friction_event_id=brief_raw["friction_event_id"],
        customer_id=brief_raw["customer_id"],
        situation_summary=brief_raw["situation_summary"],
        classification_confidence=brief_raw["classification_confidence"],
        friction_type=brief_raw["friction_type"],
        severity=brief_raw["severity"],
        tone_guidance=ToneGuidance(**brief_raw["tone_guidance"]),
        policy_options=policy_options,
        audit_log=[AuditEntry(**a) for a in audit_log],
    )


@app.get("/api/briefs/{friction_event_id}", response_model=BankerBrief)
async def get_brief(friction_event_id: str):
    # Find brief by friction_event_id
    brief_raw = None
    brief_id = None
    for fid, b in BRIEFS_RAW.items():
        if b["friction_event_id"] == friction_event_id:
            brief_raw = b
            brief_id = b["id"]
            break

    if brief_raw is None:
        raise HTTPException(status_code=404, detail="Brief not found")

    # Log brief view if not already logged
    audit_log = _audit_logs.get(brief_id, [])
    view_logged = any(a.get("action") == "Brief viewed by banker" for a in audit_log)
    if not view_logged:
        audit_log.append({
            "id": f"audit_view_{brief_id}",
            "timestamp": datetime.now().isoformat()[:19],
            "actor": "banker",
            "action": "Brief viewed by banker",
            "details": "Sarah Chen, Premier Banking opened and reviewed the brief.",
        })
        _audit_logs[brief_id] = audit_log

    return _build_brief(brief_raw, brief_id)


@app.post("/api/briefs/{friction_event_id}/actions")
async def log_action(friction_event_id: str, action_req: ActionRequest):
    """Banker logs an action: contacted, option_selected, escalated, dismissed."""
    brief_raw = None
    brief_id = None
    for fid, b in BRIEFS_RAW.items():
        if b["friction_event_id"] == friction_event_id:
            brief_raw = b
            brief_id = b["id"]
            break

    if brief_raw is None:
        raise HTTPException(status_code=404, detail="Brief not found")

    audit_log = _audit_logs.get(brief_id, [])

    action_descriptions = {
        "contacted": "Banker marked customer as contacted",
        "option_selected": f"Banker selected option: {action_req.option_id}",
        "escalated": "Case escalated to manager",
        "dismissed": "Signal dismissed — no action needed",
    }

    entry = {
        "id": f"audit_action_{brief_id}_{len(audit_log)+1}",
        "timestamp": datetime.now().isoformat()[:19],
        "actor": "banker",
        "action": action_descriptions.get(action_req.action, action_req.action),
        "details": action_req.notes or f"Action taken by {action_req.banker_name}",
    }

    if action_req.action == "option_selected" and action_req.option_id:
        option_titles = {opt["id"]: opt["title"] for opt in brief_raw["policy_options"]}
        entry["details"] = f"{action_req.banker_name} selected: {option_titles.get(action_req.option_id, action_req.option_id)}"
        _action_selections[brief_id] = action_req.option_id

    if action_req.action == "escalated":
        entry["details"] = f"Case escalated to branch manager by {action_req.banker_name}. Manager review required."

    audit_log.append(entry)
    _audit_logs[brief_id] = audit_log

    # Also update friction event status
    fe = FRICTION_EVENTS_BY_ID.get(friction_event_id)
    if fe:
        if action_req.action == "dismissed":
            fe["status"] = "dismissed"
        elif action_req.action in ("contacted", "option_selected", "escalated"):
            fe["status"] = "in_progress"

    return {"success": True, "audit_entry": entry}


# ---------------------------------------------------------------------------
# Dashboard Stats
# ---------------------------------------------------------------------------

@app.get("/api/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats():
    critical_count = sum(1 for fe in FRICTION_EVENTS if fe["severity"] == "critical")
    flagged_today = len(FRICTION_EVENTS)
    resolved = sum(1 for fe in FRICTION_EVENTS if fe["status"] in ("resolved", "dismissed"))

    return DashboardStats(
        customers_flagged_today=flagged_today,
        critical_count=critical_count,
        avg_response_time_hours=2.4,
        resolved_this_week=resolved,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
