export type Segment = 'retail' | 'premier' | 'small_business'
export type Severity = 'critical' | 'high' | 'medium' | 'low'
export type FrictionType =
  | 'timing_mismatch'
  | 'income_disruption'
  | 'expense_spike'
  | 'chronic_overdraft_risk'
  | 'fee_accumulation'
  | 'medical_financial_stress'
export type EventStatus = 'pending' | 'in_progress' | 'resolved' | 'dismissed'
export type TrustDirection = 'improving' | 'stable' | 'declining'

export interface Customer {
  id: string
  name: string
  age: number
  segment: Segment
  account_age_years: number
  trust_score: number
  trust_direction: TrustDirection
  products: string[]
  account_standing: string
  recent_history_summary: string
  current_balance: number
  monthly_income: number
}

export interface Transaction {
  id: string
  customer_id: string
  date: string
  merchant: string
  category: string
  amount: number
  balance_after: number
  is_anomaly: boolean
  anomaly_type?: string
  notes?: string
}

export interface Signal {
  type: string
  description: string
  detected_at: string
  weight: number
}

export interface FrictionEvent {
  id: string
  customer_id: string
  customer_name: string
  segment: Segment
  friction_type: FrictionType
  severity: Severity
  detected_at: string
  status: EventStatus
  classification_confidence: number
  signals: Signal[]
  features: Record<string, number>
  trust_score: number
  trust_direction: TrustDirection
}

export interface ToneGuidance {
  lead_with: string
  avoid: string[]
  suggested_opening: string
}

export interface PolicyOption {
  id: string
  title: string
  description: string
  eligible: boolean
  eligibility_reason: string
  estimated_impact: string
  requires_approval: boolean
  approval_type?: string
}

export interface AuditEntry {
  id: string
  timestamp: string
  actor: 'system' | 'banker'
  action: string
  details?: string
}

export interface BankerBrief {
  id: string
  friction_event_id: string
  customer_id: string
  situation_summary: string
  classification_confidence: number
  friction_type: FrictionType
  severity: Severity
  tone_guidance: ToneGuidance
  policy_options: PolicyOption[]
  audit_log: AuditEntry[]
}

export interface DashboardStats {
  customers_flagged_today: number
  critical_count: number
  avg_response_time_hours: number
  resolved_this_week: number
}
