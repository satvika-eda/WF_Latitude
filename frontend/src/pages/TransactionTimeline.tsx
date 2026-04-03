import { useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ReferenceLine, ResponsiveContainer, TooltipProps,
} from 'recharts'
import Header from '../components/Header'
import { useTransactions, useCustomer } from '../api'
import type { Transaction } from '../types'

const CATEGORY_ICONS: Record<string, string> = {
  payroll: '💰',
  income: '💰',
  rent: '🏠',
  utilities: '⚡',
  groceries: '🛒',
  dining: '🍽️',
  medical: '🏥',
  insurance: '🛡️',
  subscriptions: '📱',
  transfer: '↔️',
  fee: '⚠️',
  gas: '⛽',
  shopping: '🛍️',
  atm: '🏧',
  balance: '📊',
}

const ANOMALY_LABELS: Record<string, string> = {
  payroll_timing_anomaly: 'Late Payroll',
  expected_payroll_missing: 'Missing Payroll',
  last_payroll_before_gap: 'Income Gap Start',
  medical_expense_spike: 'Medical Spike',
  savings_depletion: 'Savings Depleted',
  overdraft_fee: 'Overdraft Fee',
  competing_autopays: 'Autopay Collision',
  caregiver_transfer_increase: 'Caregiver Increase',
  medical_spend_increase: 'Medical Increase',
  medical_spend_spike: 'Medical Spike',
  balance_trajectory: 'Low Balance Alert',
  balance_threshold: 'Critical Balance',
  low_balance_payroll: 'Low Balance Payroll',
  expected_invoice_missing: 'Invoice Missing',
  income_gap_proactive: 'Income Gap',
  pre_collision_balance: 'Pre-Collision Alert',
}

function formatCurrency(val: number) {
  return `$${Math.abs(val).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`
}

function CustomTooltip({ active, payload, label }: TooltipProps<number, string>) {
  if (active && payload && payload.length) {
    const balance = payload[0].value as number
    return (
      <div className="bg-white border border-gray-200 rounded-lg shadow-lg p-3 text-xs">
        <p className="font-medium text-gray-700 mb-1">{label}</p>
        <p className={`font-bold ${balance < 0 ? 'text-red-600' : 'text-gray-900'}`}>
          Balance: {balance < 0 ? '-' : ''}{formatCurrency(balance)}
        </p>
      </div>
    )
  }
  return null
}

function AnnotationMarker({
  cx, cy, type, onClick,
}: {
  cx: number; cy: number; type: string; onClick: () => void
}) {
  const config: Record<string, { color: string; symbol: string; size: number }> = {
    payroll: { color: '#22c55e', symbol: '▲', size: 14 },
    income: { color: '#22c55e', symbol: '▲', size: 14 },
    autopay: { color: '#3b82f6', symbol: '▼', size: 12 },
    fee: { color: '#ef4444', symbol: '●', size: 10 },
    anomaly: { color: '#f59e0b', symbol: '◆', size: 12 },
  }
  const c = config[type] || config.anomaly
  return (
    <g
      transform={`translate(${cx},${cy})`}
      onClick={onClick}
      style={{ cursor: 'pointer' }}
    >
      <circle r={9} fill="white" stroke={c.color} strokeWidth={1.5} />
      <text
        textAnchor="middle"
        dominantBaseline="middle"
        fontSize={c.size * 0.6}
        fill={c.color}
        y={0.5}
      >
        {c.symbol}
      </text>
    </g>
  )
}

export default function TransactionTimeline() {
  const { customerId } = useParams<{ customerId: string }>()
  const navigate = useNavigate()
  const [highlightedTx, setHighlightedTx] = useState<string | null>(null)

  const { data: transactions, isLoading } = useTransactions(customerId!)
  const { data: customer } = useCustomer(customerId!)

  // Find the friction event ID for this customer to link back
  const frictionEventId = customerId ? {
    cust_001: 'fe_001', cust_002: 'fe_002', cust_003: 'fe_003', cust_004: 'fe_004',
    cust_005: 'fe_005', cust_006: 'fe_006', cust_007: 'fe_007', cust_008: 'fe_008',
  }[customerId] : undefined

  const chartData = (transactions ?? [])
    .filter(tx => tx.category !== 'balance')
    .map(tx => ({
      date: new Date(tx.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
      balance: tx.balance_after,
      tx,
    }))

  const minBalance = Math.min(...chartData.map(d => d.balance))
  const maxBalance = Math.max(...chartData.map(d => d.balance))
  const yDomain = [Math.min(minBalance * 1.1, -200), maxBalance * 1.05]

  // Find anomaly indices for chart markers
  const anomalyPoints = chartData
    .map((d, i) => ({ ...d, index: i }))
    .filter(d => d.tx.is_anomaly)

  const handleTxClick = useCallback((txId: string) => {
    setHighlightedTx(txId)
    setTimeout(() => {
      const el = document.getElementById(`tx-${txId}`)
      el?.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }, 100)
  }, [])

  return (
    <div className="min-h-screen bg-gray-50">
      <Header
        backHref={frictionEventId ? `/brief/${frictionEventId}` : '/'}
        backLabel="Back to Brief"
      />

      <main className="max-w-7xl mx-auto px-6 py-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-5">
          <div>
            <h1 className="text-xl font-bold text-wf-navy">
              {customer?.name ?? 'Customer'} — Transaction History
            </h1>
            <p className="text-sm text-gray-500 mt-0.5">Last 90 days · {transactions?.length ?? 0} transactions</p>
          </div>
          {customer && (
            <div className="text-right">
              <p className="text-sm text-gray-500">Current Balance</p>
              <p className={`text-xl font-bold ${customer.current_balance < 0 ? 'text-red-600' : 'text-gray-900'}`}>
                {customer.current_balance < 0 ? '-' : ''}{formatCurrency(customer.current_balance)}
              </p>
            </div>
          )}
        </div>

        {/* Chart */}
        <div className="bg-white rounded-lg border border-gray-200 p-5 mb-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-wf-navy">Account Balance — 90 Day View</h2>
            <div className="flex items-center gap-4 text-xs text-gray-500">
              <span className="flex items-center gap-1">
                <span className="text-green-500 font-bold">▲</span> Payroll
              </span>
              <span className="flex items-center gap-1">
                <span className="text-blue-500 font-bold">▼</span> Autopayment
              </span>
              <span className="flex items-center gap-1">
                <span className="text-red-500 font-bold">●</span> Fee
              </span>
              <span className="flex items-center gap-1">
                <span className="text-amber-500 font-bold">◆</span> Anomaly
              </span>
            </div>
          </div>

          {isLoading ? (
            <div className="h-64 flex items-center justify-center text-gray-400 text-sm">
              Loading chart...
            </div>
          ) : (
            <ResponsiveContainer width="100%" height={280}>
              <AreaChart data={chartData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="balanceGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0.05} />
                  </linearGradient>
                  <linearGradient id="negativeGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ef4444" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#ef4444" stopOpacity={0.05} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" />
                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 11, fill: '#94a3b8' }}
                  tickLine={false}
                  axisLine={{ stroke: '#E2E8F0' }}
                  interval={Math.floor(chartData.length / 8)}
                />
                <YAxis
                  tick={{ fontSize: 11, fill: '#94a3b8' }}
                  tickLine={false}
                  axisLine={false}
                  tickFormatter={v => `$${(v / 1000).toFixed(0)}k`}
                  domain={yDomain}
                  width={50}
                />
                <Tooltip content={<CustomTooltip />} />
                <ReferenceLine y={0} stroke="#ef4444" strokeDasharray="4 2" strokeWidth={1.5} />
                <Area
                  type="monotone"
                  dataKey="balance"
                  stroke="#22c55e"
                  strokeWidth={2}
                  fill="url(#balanceGradient)"
                  dot={(props) => {
                    const { cx, cy, payload } = props
                    if (!payload?.tx) return <g key={`dot-${props.index}`} />
                    const tx = payload.tx as Transaction
                    let markerType: string | null = null
                    if (tx.is_anomaly) markerType = 'anomaly'
                    else if (tx.category === 'fee') markerType = 'fee'
                    else if (tx.category === 'payroll' || tx.category === 'income') markerType = 'payroll'
                    else if (tx.category === 'rent' || (tx.amount < -500 && tx.category !== 'transfer')) markerType = 'autopay'
                    if (!markerType) return <g key={`dot-${props.index}`} />
                    return (
                      <AnnotationMarker
                        key={`marker-${tx.id}`}
                        cx={cx}
                        cy={cy}
                        type={markerType}
                        onClick={() => handleTxClick(tx.id)}
                      />
                    )
                  }}
                  activeDot={{ r: 5, fill: '#3b82f6', strokeWidth: 2, stroke: 'white' }}
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Transaction list */}
        <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
          <div className="px-5 py-4 border-b border-gray-100">
            <h2 className="text-sm font-semibold text-wf-navy">Transactions</h2>
          </div>
          <div className="overflow-y-auto max-h-[500px]">
            <table className="w-full">
              <thead className="sticky top-0 bg-white z-10">
                <tr className="border-b border-gray-200 bg-gray-50">
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-2.5 uppercase tracking-widest">Date</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-2.5 uppercase tracking-widest">Merchant</th>
                  <th className="text-left text-[10px] font-bold text-wf-navy px-5 py-2.5 uppercase tracking-widest">Category</th>
                  <th className="text-right text-[10px] font-bold text-wf-navy px-5 py-2.5 uppercase tracking-widest">Amount</th>
                  <th className="text-right text-[10px] font-bold text-wf-navy px-5 py-2.5 uppercase tracking-widest">Balance</th>
                  <th className="px-5 py-2.5"></th>
                </tr>
              </thead>
              <tbody>
                {(transactions ?? []).filter(tx => tx.category !== 'balance').map(tx => (
                  <tr
                    id={`tx-${tx.id}`}
                    key={tx.id}
                    onClick={() => setHighlightedTx(tx.id)}
                    className={`border-b border-gray-100 last:border-0 cursor-pointer transition-colors ${
                      highlightedTx === tx.id
                        ? 'bg-amber-50 border-amber-200'
                        : 'hover:bg-gray-50'
                    }`}
                  >
                    <td className="px-5 py-3 text-sm text-gray-600 tabular-nums whitespace-nowrap">
                      {new Date(tx.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                    </td>
                    <td className="px-5 py-3">
                      <div className="flex items-center gap-2">
                        <span className="text-base">{CATEGORY_ICONS[tx.category] || '💳'}</span>
                        <span className="text-sm text-gray-800">{tx.merchant}</span>
                      </div>
                    </td>
                    <td className="px-5 py-3">
                      <span className="text-xs text-gray-500 capitalize">{tx.category}</span>
                    </td>
                    <td className={`px-5 py-3 text-sm font-medium tabular-nums text-right ${
                      tx.amount > 0 ? 'text-green-600' : 'text-gray-800'
                    }`}>
                      {tx.amount > 0 ? '+' : ''}{tx.amount < 0 ? '-' : ''}${Math.abs(tx.amount).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                    </td>
                    <td className={`px-5 py-3 text-sm tabular-nums text-right ${
                      tx.balance_after < 0 ? 'text-red-600 font-medium' : 'text-gray-600'
                    }`}>
                      {tx.balance_after < 0 ? '-' : ''}${Math.abs(tx.balance_after).toLocaleString('en-US', { minimumFractionDigits: 2 })}
                    </td>
                    <td className="px-5 py-3 text-right">
                      {tx.is_anomaly && (
                        <span className="inline-flex items-center gap-1 px-2 py-0.5 bg-amber-100 border border-amber-200 text-amber-700 text-xs rounded-full font-medium">
                          <span className="w-1.5 h-1.5 rounded-full bg-amber-500" />
                          {ANOMALY_LABELS[tx.anomaly_type ?? ''] || 'Flagged'}
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  )
}
