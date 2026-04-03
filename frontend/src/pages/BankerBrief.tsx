import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import Header from '../components/Header'
import { SeverityBadge, FrictionBadge, SegmentBadge } from '../components/Badges'
import { useBrief, useFrictionEvent, useCustomer, useLogAction } from '../api'
import type { PolicyOption, AuditEntry } from '../types'

function TrustArrow({ direction }: { direction: string }) {
  if (direction === 'improving') return <span className="text-green-500 text-sm">↑</span>
  if (direction === 'declining') return <span className="text-red-500 text-sm">↓</span>
  return <span className="text-gray-400 text-sm">→</span>
}

function ConfidenceBar({ value, label }: { value: number; label: string }) {
  const color = value >= 0.9 ? 'bg-green-500' : value >= 0.75 ? 'bg-amber-400' : 'bg-orange-500'
  return (
    <div className="flex items-center gap-3">
      <div className="flex-1 h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full ${color} rounded-full`} style={{ width: `${value * 100}%` }} />
      </div>
      <span className="text-xs font-semibold text-gray-700 tabular-nums w-8">{Math.round(value * 100)}%</span>
      <span className="text-xs text-gray-500">{label}</span>
    </div>
  )
}

function SignalRow({ signal, index }: { signal: { type: string; description: string; detected_at: string; weight: number }; index: number }) {
  const colors = ['bg-blue-500', 'bg-purple-500', 'bg-orange-500', 'bg-pink-500', 'bg-indigo-500']
  const color = colors[index % colors.length]
  return (
    <div className="py-3 border-b border-gray-100 last:border-0">
      <div className="flex items-start justify-between gap-4 mb-1.5">
        <div className="flex items-center gap-2">
          <span className={`w-2 h-2 rounded-full ${color} shrink-0 mt-0.5`} />
          <span className="text-sm font-medium text-gray-800">{signal.type}</span>
        </div>
        <span className="text-xs text-gray-400 tabular-nums shrink-0">
          {new Date(signal.detected_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
        </span>
      </div>
      <p className="text-sm text-gray-600 ml-4 mb-2">{signal.description}</p>
      <div className="ml-4 flex items-center gap-2">
        <div className="flex-1 h-1 bg-gray-200 rounded-full overflow-hidden max-w-[200px]">
          <div className={`h-full ${color} rounded-full`} style={{ width: `${signal.weight * 100}%` }} />
        </div>
        <span className="text-xs text-gray-400">{Math.round(signal.weight * 100)}% weight</span>
      </div>
    </div>
  )
}

function PolicyCard({
  option,
  onSelect,
  isSelected,
}: {
  option: PolicyOption
  onSelect: (id: string) => void
  isSelected: boolean
}) {
  return (
    <div className={`border rounded-xl p-4 transition-all ${
      isSelected
        ? 'border-green-400 bg-green-50/50'
        : option.eligible
        ? 'border-gray-200 bg-white hover:border-blue-300 hover:shadow-sm'
        : 'border-gray-100 bg-gray-50/50 opacity-60'
    }`}>
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-center gap-2">
          {isSelected && (
            <div className="w-4 h-4 rounded-full bg-green-500 flex items-center justify-center">
              <svg className="w-2.5 h-2.5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
              </svg>
            </div>
          )}
          <h4 className="text-sm font-semibold text-gray-900">{option.title}</h4>
        </div>
        <div className="flex items-center gap-1.5 shrink-0">
          {option.requires_approval && (
            <span className="px-1.5 py-0.5 bg-amber-100 text-amber-700 border border-amber-200 rounded text-xs font-medium">
              Mgr Approval
            </span>
          )}
          {option.eligible ? (
            <span className="px-1.5 py-0.5 bg-green-100 text-green-700 border border-green-200 rounded text-xs font-medium">
              Eligible
            </span>
          ) : (
            <span className="px-1.5 py-0.5 bg-gray-100 text-gray-500 border border-gray-200 rounded text-xs font-medium">
              Not eligible
            </span>
          )}
        </div>
      </div>
      <p className="text-sm text-gray-600 mb-2">{option.description}</p>
      <div className="bg-gray-50 rounded-lg px-3 py-2 mb-2">
        <p className="text-xs text-gray-500 mb-0.5">Eligibility</p>
        <p className="text-xs text-gray-700">{option.eligibility_reason}</p>
      </div>
      <div className="bg-blue-50 rounded-lg px-3 py-2 mb-3">
        <p className="text-xs text-blue-500 mb-0.5">Estimated Impact</p>
        <p className="text-xs text-blue-800">{option.estimated_impact}</p>
      </div>
      {option.eligible && !isSelected && (
        <button
          onClick={() => onSelect(option.id)}
          className="w-full py-1.5 bg-wf-red text-white text-xs font-medium rounded-lg hover:bg-wf-red-dark transition-colors"
        >
          Select This Option
        </button>
      )}
      {isSelected && (
        <div className="w-full py-1.5 bg-green-100 text-green-700 text-xs font-medium rounded-lg text-center">
          Selected
        </div>
      )}
    </div>
  )
}

function AuditTimeline({ entries }: { entries: AuditEntry[] }) {
  return (
    <div className="space-y-0">
      {entries.map((entry, idx) => (
        <div key={entry.id} className="flex gap-3">
          <div className="flex flex-col items-center">
            <div className={`w-2.5 h-2.5 rounded-full mt-1 shrink-0 ${
              entry.actor === 'system' ? 'bg-gray-400' : 'bg-wf-red'
            }`} />
            {idx < entries.length - 1 && <div className="w-px flex-1 bg-gray-200 my-1" />}
          </div>
          <div className="pb-3">
            <div className="flex items-center gap-2 mb-0.5">
              <span className="text-xs font-medium text-gray-800">{entry.action}</span>
              <span className={`text-xs px-1.5 rounded ${
                entry.actor === 'system' ? 'bg-gray-100 text-gray-500' : 'bg-red-50 text-wf-red'
              }`}>
                {entry.actor === 'system' ? 'System' : 'Banker'}
              </span>
            </div>
            {entry.details && <p className="text-xs text-gray-500 mb-0.5">{entry.details}</p>}
            <p className="text-xs text-gray-400">
              {new Date(entry.timestamp).toLocaleString('en-US', {
                month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit',
              })}
            </p>
          </div>
        </div>
      ))}
    </div>
  )
}

export default function BankerBrief() {
  const { frictionEventId } = useParams<{ frictionEventId: string }>()
  const navigate = useNavigate()
  const [auditExpanded, setAuditExpanded] = useState(true)
  const [selectedOption, setSelectedOption] = useState<string | null>(null)
  const [copyFeedback, setCopyFeedback] = useState(false)

  const { data: brief, isLoading: briefLoading } = useBrief(frictionEventId!)
  const { data: event } = useFrictionEvent(frictionEventId!)
  const { data: customer } = useCustomer(event?.customer_id ?? '')
  const logAction = useLogAction(frictionEventId!)

  if (briefLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Header backHref="/" backLabel="Dashboard" />
        <div className="flex items-center justify-center h-96 text-gray-400 text-sm">
          Loading brief...
        </div>
      </div>
    )
  }

  if (!brief || !event) {
    return (
      <div className="min-h-screen bg-gray-50">
        <Header backHref="/" backLabel="Dashboard" />
        <div className="flex items-center justify-center h-96 text-gray-400 text-sm">
          Brief not found.
        </div>
      </div>
    )
  }

  const handleAction = (action: string, optionId?: string) => {
    if (action === 'option_selected' && optionId) {
      setSelectedOption(optionId)
    }
    logAction.mutate({ action, option_id: optionId })
  }

  const copyOpening = () => {
    navigator.clipboard.writeText(brief.tone_guidance.suggested_opening)
    setCopyFeedback(true)
    setTimeout(() => setCopyFeedback(false), 2000)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header backHref="/" backLabel="Dashboard" />

      <main className="max-w-7xl mx-auto px-6 py-6">
        {/* Top bar */}
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gray-200 flex items-center justify-center text-sm font-bold text-gray-600">
              {event.customer_name.split(' ').map(n => n[0]).join('')}
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-lg font-bold text-wf-navy">{event.customer_name}</h1>
                {customer && <span className="text-sm text-gray-500">age {customer.age}</span>}
              </div>
              <div className="flex items-center gap-2 mt-0.5">
                <SegmentBadge segment={event.segment} />
                {customer && (
                  <span className="text-xs text-gray-500 bg-gray-100 border border-gray-200 rounded px-2 py-0.5">
                    {customer.account_age_years.toFixed(1)} yr account
                  </span>
                )}
                <SeverityBadge severity={event.severity} />
                <FrictionBadge type={event.friction_type} />
              </div>
            </div>
          </div>
          <div className="text-right">
            <div className="flex items-center gap-1 justify-end">
              <span className="text-sm font-semibold text-gray-800">{event.trust_score}</span>
              <TrustArrow direction={event.trust_direction} />
              <span className="text-xs text-gray-400 ml-1">Trust Score</span>
            </div>
            <div className="w-24 h-1.5 bg-gray-200 rounded-full overflow-hidden mt-1 ml-auto">
              <div
                className={`h-full rounded-full ${event.trust_score >= 75 ? 'bg-green-500' : event.trust_score >= 50 ? 'bg-amber-400' : 'bg-red-500'}`}
                style={{ width: `${event.trust_score}%` }}
              />
            </div>
          </div>
        </div>

        {/* Two-panel layout */}
        <div className="flex gap-5">
          {/* LEFT PANEL — 60% */}
          <div className="flex-[3] space-y-4">
            {/* Situation summary */}
            <div className="bg-white rounded-lg border border-gray-200 p-5">
              <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest mb-3">
                Situation Summary
              </h2>
              <p className="text-sm text-gray-800 leading-relaxed">
                {brief.situation_summary}
              </p>
              <div className="mt-4">
                <ConfidenceBar
                  value={brief.classification_confidence}
                  label={brief.classification_confidence >= 0.9 ? 'High confidence' : brief.classification_confidence >= 0.75 ? 'Moderate confidence' : 'Low confidence'}
                />
              </div>
            </div>

            {/* Signal evidence */}
            <div className="bg-white rounded-lg border border-gray-200 p-5">
              <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest mb-3">
                Signal Evidence
                <span className="ml-2 text-gray-400 font-normal normal-case">
                  — {event.signals.length} signals contributed to this classification
                </span>
              </h2>
              {event.signals.map((signal, i) => (
                <SignalRow key={i} signal={signal} index={i} />
              ))}
            </div>

            {/* Customer context */}
            {customer && (
              <div className="bg-white rounded-lg border border-gray-200 p-5">
                <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest mb-3">
                  Customer Context
                </h2>
                <div className="grid grid-cols-2 gap-4 mb-4">
                  <div>
                    <p className="text-xs text-gray-400 mb-1">Account Standing</p>
                    <p className="text-sm text-gray-800">{customer.account_standing}</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-400 mb-1">Current Balance</p>
                    <p className={`text-sm font-semibold ${customer.current_balance < 0 ? 'text-red-600' : 'text-gray-800'}`}>
                      ${customer.current_balance.toLocaleString('en-US', { minimumFractionDigits: 2 })}
                    </p>
                  </div>
                </div>
                <div className="mb-4">
                  <p className="text-xs text-gray-400 mb-1">Recent History</p>
                  <p className="text-sm text-gray-600">{customer.recent_history_summary}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-400 mb-2">Products Held</p>
                  <div className="flex flex-wrap gap-1.5">
                    {customer.products.map(p => (
                      <span key={p} className="px-2 py-0.5 bg-gray-100 border border-gray-200 text-xs text-gray-600 rounded-full">
                        {p}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {/* Audit log */}
            <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
              <button
                onClick={() => setAuditExpanded(!auditExpanded)}
                className="w-full flex items-center justify-between px-5 py-4 border-b border-gray-100 hover:bg-gray-50 transition-colors"
              >
                <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest">
                  Audit Log
                  <span className="ml-2 text-gray-400 font-normal normal-case">
                    — {brief.audit_log.length} entries
                  </span>
                </h2>
                <svg
                  className={`w-4 h-4 text-gray-400 transition-transform ${auditExpanded ? 'rotate-180' : ''}`}
                  fill="none" viewBox="0 0 24 24" stroke="currentColor"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              {auditExpanded && (
                <div className="p-5">
                  <AuditTimeline entries={brief.audit_log} />
                </div>
              )}
            </div>
          </div>

          {/* RIGHT PANEL — 40% */}
          <div className="flex-[2] space-y-4">
            {/* Tone guidance */}
            <div className="bg-white rounded-lg border border-gray-200 p-5">
              <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest mb-4">
                Call Guidance
              </h2>
              <div className="mb-4">
                <p className="text-xs font-medium text-green-700 mb-1.5 flex items-center gap-1">
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  Lead with
                </p>
                <p className="text-sm text-gray-700 bg-green-50 border border-green-100 rounded-lg p-3">
                  {brief.tone_guidance.lead_with}
                </p>
              </div>
              <div className="mb-4">
                <p className="text-xs font-medium text-red-600 mb-1.5 flex items-center gap-1">
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                  Avoid saying
                </p>
                <ul className="space-y-1.5">
                  {brief.tone_guidance.avoid.map((item, i) => (
                    <li key={i} className="text-xs text-gray-600 flex items-start gap-2">
                      <span className="text-red-400 mt-0.5 shrink-0">×</span>
                      {item}
                    </li>
                  ))}
                </ul>
              </div>
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <p className="text-xs font-medium text-blue-700 flex items-center gap-1">
                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                    </svg>
                    Suggested opening line
                  </p>
                  <button
                    onClick={copyOpening}
                    className={`text-xs px-2 py-0.5 rounded transition-colors ${
                      copyFeedback ? 'bg-green-100 text-green-600' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                    }`}
                  >
                    {copyFeedback ? 'Copied!' : 'Copy'}
                  </button>
                </div>
                <div className="bg-blue-50 border border-blue-100 rounded-lg p-3">
                  <p className="text-sm text-blue-900 leading-relaxed italic">
                    "{brief.tone_guidance.suggested_opening}"
                  </p>
                </div>
              </div>
            </div>

            {/* Policy options */}
            <div className="bg-white rounded-lg border border-gray-200 p-5">
              <h2 className="text-[10px] font-bold text-wf-navy uppercase tracking-widest mb-3">
                Policy Options
                <span className="ml-2 text-gray-400 font-normal normal-case">
                  — {brief.policy_options.filter(o => o.eligible).length} eligible
                </span>
              </h2>
              <div className="space-y-3">
                {brief.policy_options.map(opt => (
                  <PolicyCard
                    key={opt.id}
                    option={opt}
                    isSelected={selectedOption === opt.id || brief.audit_log.some(a => a.action.includes(opt.id) || a.details?.includes(opt.title))}
                    onSelect={id => handleAction('option_selected', id)}
                  />
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Action bar */}
        <div className="mt-5 bg-wf-navy rounded-lg border border-wf-navy p-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-xs text-blue-300 font-medium uppercase tracking-wider mr-1">Actions:</span>
            <button
              onClick={() => handleAction('contacted')}
              className="px-3 py-1.5 bg-green-500 text-white text-xs font-semibold rounded hover:bg-green-600 transition-colors"
            >
              Mark as Contacted
            </button>
            <button
              onClick={() => handleAction('escalated')}
              className="px-3 py-1.5 bg-wf-gold text-wf-navy text-xs font-semibold rounded hover:bg-wf-gold-dark transition-colors"
            >
              Escalate to Manager
            </button>
            <button
              onClick={() => handleAction('dismissed')}
              className="px-3 py-1.5 bg-white/10 text-white/80 text-xs font-medium rounded hover:bg-white/20 transition-colors border border-white/20"
            >
              Dismiss Signal
            </button>
          </div>
          <button
            onClick={() => event && navigate(`/customer/${event.customer_id}/transactions`)}
            className="px-3 py-1.5 bg-white/10 border border-white/25 text-white text-xs font-medium rounded hover:bg-white/20 transition-colors flex items-center gap-1.5"
          >
            <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            View Transaction History
          </button>
        </div>
      </main>
    </div>
  )
}
