import type { Severity, FrictionType, Segment } from '../types'

export const SEVERITY_COLORS: Record<Severity, string> = {
  critical: 'bg-red-100 text-red-700 border-red-200',
  high: 'bg-orange-100 text-orange-700 border-orange-200',
  medium: 'bg-amber-100 text-amber-700 border-amber-200',
  low: 'bg-gray-100 text-gray-600 border-gray-200',
}

export const SEVERITY_DOT: Record<Severity, string> = {
  critical: 'bg-red-500',
  high: 'bg-orange-500',
  medium: 'bg-amber-400',
  low: 'bg-gray-400',
}

export const FRICTION_LABELS: Record<FrictionType, string> = {
  timing_mismatch: 'Timing Mismatch',
  income_disruption: 'Income Disruption',
  expense_spike: 'Expense Spike',
  chronic_overdraft_risk: 'Chronic Overdraft',
  fee_accumulation: 'Fee Accumulation',
  medical_financial_stress: 'Medical Stress',
}

export const FRICTION_COLORS: Record<FrictionType, string> = {
  timing_mismatch: 'bg-blue-100 text-blue-700 border-blue-200',
  income_disruption: 'bg-purple-100 text-purple-700 border-purple-200',
  expense_spike: 'bg-orange-100 text-orange-700 border-orange-200',
  chronic_overdraft_risk: 'bg-red-100 text-red-700 border-red-200',
  fee_accumulation: 'bg-yellow-100 text-yellow-700 border-yellow-200',
  medical_financial_stress: 'bg-pink-100 text-pink-700 border-pink-200',
}

export const SEGMENT_COLORS: Record<Segment, string> = {
  retail: 'bg-gray-100 text-gray-600 border-gray-200',
  premier: 'bg-amber-50 text-amber-800 border-amber-300',
  small_business: 'bg-teal-50 text-teal-700 border-teal-200',
}

export const SEGMENT_LABELS: Record<Segment, string> = {
  retail: 'Retail',
  premier: 'Premier',
  small_business: 'Business',
}

interface BadgeProps {
  children: React.ReactNode
  className?: string
}

export function Badge({ children, className }: BadgeProps) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${className}`}>
      {children}
    </span>
  )
}

export function SeverityBadge({ severity }: { severity: Severity }) {
  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded text-xs font-medium border ${SEVERITY_COLORS[severity]}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${SEVERITY_DOT[severity]}`} />
      {severity.charAt(0).toUpperCase() + severity.slice(1)}
    </span>
  )
}

export function SeverityDot({ severity }: { severity: Severity }) {
  return (
    <span className={`inline-flex w-2 h-2 rounded-full ${SEVERITY_DOT[severity]}`} title={severity} />
  )
}

export function FrictionBadge({ type }: { type: FrictionType }) {
  return (
    <Badge className={FRICTION_COLORS[type]}>
      {FRICTION_LABELS[type]}
    </Badge>
  )
}

export function SegmentBadge({ segment }: { segment: Segment }) {
  return (
    <Badge className={SEGMENT_COLORS[segment]}>
      {SEGMENT_LABELS[segment]}
    </Badge>
  )
}

export function TrustBar({ score }: { score: number }) {
  const color = score >= 75 ? 'bg-green-500' : score >= 50 ? 'bg-amber-400' : 'bg-red-500'
  return (
    <div className="flex items-center gap-2">
      <div className="w-16 h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full`} style={{ width: `${score}%` }} />
      </div>
      <span className="text-xs text-gray-500 tabular-nums">{score}</span>
    </div>
  )
}
