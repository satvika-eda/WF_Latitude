from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class Customer(BaseModel):
    id: str
    name: str
    age: int
    segment: str  # retail, premier, small_business
    account_age_years: float
    trust_score: float  # 0-100
    trust_direction: str  # improving, stable, declining
    products: List[str]
    account_standing: str
    recent_history_summary: str
    current_balance: float
    monthly_income: float


class Transaction(BaseModel):
    id: str
    customer_id: str
    date: str
    merchant: str
    category: str
    amount: float  # positive = credit, negative = debit
    balance_after: float
    is_anomaly: bool
    anomaly_type: Optional[str] = None
    notes: Optional[str] = None


class Signal(BaseModel):
    type: str
    description: str
    detected_at: str
    weight: float  # 0-1, contribution to classification


class FrictionEvent(BaseModel):
    id: str
    customer_id: str
    customer_name: str
    segment: str
    friction_type: str
    severity: str  # critical, high, medium, low
    detected_at: str
    status: str  # pending, in_progress, resolved, dismissed
    classification_confidence: float
    signals: List[Signal]
    features: dict
    trust_score: float
    trust_direction: str


class ToneGuidance(BaseModel):
    lead_with: str
    avoid: List[str]
    suggested_opening: str


class PolicyOption(BaseModel):
    id: str
    title: str
    description: str
    eligible: bool
    eligibility_reason: str
    estimated_impact: str
    requires_approval: bool
    approval_type: Optional[str] = None


class AuditEntry(BaseModel):
    id: str
    timestamp: str
    actor: str  # system, banker
    action: str
    details: Optional[str] = None


class BankerBrief(BaseModel):
    id: str
    friction_event_id: str
    customer_id: str
    situation_summary: str
    classification_confidence: float
    friction_type: str
    severity: str
    tone_guidance: ToneGuidance
    policy_options: List[PolicyOption]
    audit_log: List[AuditEntry]


class ActionRequest(BaseModel):
    action: str  # contacted, option_selected, escalated, dismissed
    option_id: Optional[str] = None
    notes: Optional[str] = None
    banker_name: str = "Sarah Chen"


class DashboardStats(BaseModel):
    customers_flagged_today: int
    critical_count: int
    avg_response_time_hours: float
    resolved_this_week: int
