import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import Header from '../components/Header'
import {
  FrictionBadge, SegmentBadge, TrustBar,
  SEVERITY_DOT,
} from '../components/Badges'
import { useFrictionEvents, useDashboardStats } from '../api'
import type { FrictionEvent } from '../types'

const STATUS_LABELS: Record<string, string> = {
  pending: 'Pending',
  in_progress: 'In Progress',
  resolved: 'Resolved',
  dismissed: 'Dismissed',
}

const STATUS_COLORS: Record<string, string> = {
  pending: 'text-amber-600 bg-amber-50 border-amber-200',
  in_progress: 'text-blue-600 bg-blue-50 border-blue-200',
  resolved: 'text-green-600 bg-green-50 border-green-200',
  dismissed: 'text-gray-500 bg-gray-50 border-gray-200',
}

const FILTER_TABS = [
  { id: 'all', label: 'All' },
  { id: 'critical', label: 'Critical' },
  { id: 'pending', label: 'Pending' },
  { id: 'in_progress', label: 'In Progress' },
]

function MetricCard({ label, value, sub, accent }: {
  label: string; value: string | number; sub?: string; accent?: boolean
}) {
  return (
    <div className={`bg-white rounded-lg border p-5 ${accent ? 'border-l-4 border-l-wf-red border-gray-200' : 'border-gray-200'}`}>
      <p className="text-[10px] text-gray-500 font-semibold uppercase tracking-widest mb-1.5">{label}</p>
      <p className={`text-3xl font-bold ${accent ? 'text-wf-red' : 'text-wf-navy'}`}>{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-1.5">{sub}</p>}
    </div>
  )
}

function formatTimeAgo(dateStr: string) {
  const now = new Date('2026-04-02T12:00:00')
  const then = new Date(dateStr)
  const diffHours = Math.floor((now.getTime() - then.getTime()) / 3600000)
  if (diffHours < 1) return 'Just now'
  if (diffHours < 24) return `${diffHours}h ago`
  const days = Math.floor(diffHours / 24)
  return `${days}d ago`
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [activeFilter, setActiveFilter] = useState('all')
  const { data: events, isLoading } = useFrictionEvents(activeFilter)
  const { data: stats } = useDashboardStats()

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <main className="max-w-7xl mx-auto px-6 py-6">
        {/* Page header */}
        <div className="mb-6">
          <h1 className="text-xl font-bold text-wf-navy">Friction Intelligence Dashboard</h1>
          <p className="text-sm text-gray-500 mt-0.5">
            Customers experiencing financial friction — reviewed and sorted by severity
          </p>
        </div>

        {/* Metric cards */}
        <div className="grid grid-cols-4 gap-4 mb-6">
          <MetricCard
            label="Customers Flagged Today"
            value={stats?.customers_flagged_today ?? '—'}
            sub="Active friction events"
            accent
          />
          <MetricCard
            label="Critical Severity"
            value={stats?.critical_count ?? '—'}
            sub="Require immediate attention"
            accent
          />
          <MetricCard
            label="Avg Response Time"
            value={stats ? `${stats.avg_response_time_hours}h` : '—'}
            sub="Time from detection to contact"
          />
          <MetricCard
            label="Resolved This Week"
            value={stats?.resolved_this_week ?? '—'}
            sub="Actioned and closed"
          />
        </div>

        {/* Friction events table */}
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          <div className="px-5 border-b border-gray-200 flex items-center justify-between">
            <h2 className="font-semibold text-wf-navy text-sm py-4">Active Friction Events</h2>
            {/* Filter tabs — underline style */}
            <div className="flex items-center gap-0">
              {FILTER_TABS.map(tab => (
                <button
                  key={tab.id}
                  onClick={() => setActiveFilter(tab.id)}
                  className={`px-4 py-4 text-xs font-semibold border-b-2 transition-all ${
                    activeFilter === tab.id
                      ? 'border-wf-red text-wf-red'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  {tab.label}
                  {tab.id === 'critical' && (
                    <span className="ml-1.5 bg-red-100 text-red-600 px-1.5 py-0.5 rounded-full text-[10px] font-bold">
                      {stats?.critical_count ?? ''}
                    </span>
                  )}
                </button>
              ))}
            </div>
          </div>

          {isLoading ? (
            <div className="py-16 text-center text-gray-400 text-sm">Loading events...</div>
          ) : (
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200 bg-gray-50">
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Customer</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Friction Type</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Severity</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Detected</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Trust Score</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-3 uppercase tracking-widest">Status</th>
                  <th className="px-5 py-3"></th>
                </tr>
              </thead>
              <tbody>
                {(events ?? []).map((event: FrictionEvent, idx) => (
                  <tr
                    key={event.id}
                    onClick={() => navigate(`/brief/${event.id}`)}
                    className={`cursor-pointer hover:bg-red-50/30 transition-colors border-b border-gray-100 last:border-0 ${
                      idx % 2 === 0 ? '' : 'bg-gray-50/30'
                    }`}
                  >
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-2">
                        <div className="w-7 h-7 rounded-full bg-gray-200 flex items-center justify-center text-xs font-semibold text-gray-600 shrink-0">
                          {event.customer_name.split(' ').map(n => n[0]).join('')}
                        </div>
                        <div>
                          <p className="text-sm font-medium text-gray-900">{event.customer_name}</p>
                          <SegmentBadge segment={event.segment} />
                        </div>
                      </div>
                    </td>
                    <td className="px-5 py-3.5">
                      <FrictionBadge type={event.friction_type} />
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="flex items-center gap-2">
                        <span className={`w-2 h-2 rounded-full ${SEVERITY_DOT[event.severity]}`} />
                        <span className="text-sm text-gray-700 capitalize">{event.severity}</span>
                      </div>
                    </td>
                    <td className="px-5 py-3.5 text-sm text-gray-500">
                      {formatTimeAgo(event.detected_at)}
                    </td>
                    <td className="px-5 py-3.5">
                      <TrustBar score={event.trust_score} />
                    </td>
                    <td className="px-5 py-3.5">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${STATUS_COLORS[event.status]}`}>
                        {STATUS_LABELS[event.status]}
                      </span>
                    </td>
                    <td className="px-5 py-3.5 text-right">
                      <button
                        onClick={e => { e.stopPropagation(); navigate(`/brief/${event.id}`) }}
                        className="px-3 py-1.5 bg-wf-red text-white text-xs font-medium rounded-lg hover:bg-wf-red-dark transition-colors"
                      >
                        View Brief
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Legend */}
        <div className="mt-4 flex items-center gap-6 text-xs text-gray-400">
          <span>Severity:</span>
          {(['critical', 'high', 'medium', 'low'] as const).map(s => (
            <span key={s} className="flex items-center gap-1">
              <span className={`w-2 h-2 rounded-full ${SEVERITY_DOT[s]}`} />
              {s.charAt(0).toUpperCase() + s.slice(1)}
            </span>
          ))}
        </div>
      </main>
    </div>
  )
}
