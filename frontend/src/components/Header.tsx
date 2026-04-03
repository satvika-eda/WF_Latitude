import { useNavigate } from 'react-router-dom'

interface HeaderProps {
  backHref?: string
  backLabel?: string
}

function StagecoachIcon({ className }: { className?: string }) {
  return (
    <svg className={className} viewBox="0 0 44 28" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
      {/* Coach body */}
      <rect x="7" y="1" width="30" height="17" rx="2.5" />
      {/* Windows */}
      <rect x="10" y="4" width="8.5" height="8" rx="1.5" fill="#D71E28" />
      <rect x="22.5" y="4" width="8.5" height="8" rx="1.5" fill="#D71E28" />
      {/* Undercarriage bar */}
      <rect x="4" y="17" width="36" height="2.5" rx="1" />
      {/* Front wheel */}
      <circle cx="12" cy="24" r="4" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <line x1="12" y1="20" x2="12" y2="28" stroke="currentColor" strokeWidth="1" />
      <line x1="8" y1="24" x2="16" y2="24" stroke="currentColor" strokeWidth="1" />
      {/* Rear wheel */}
      <circle cx="32" cy="24" r="4" fill="none" stroke="currentColor" strokeWidth="1.8" />
      <line x1="32" y1="20" x2="32" y2="28" stroke="currentColor" strokeWidth="1" />
      <line x1="28" y1="24" x2="36" y2="24" stroke="currentColor" strokeWidth="1" />
      {/* Tongue / hitch */}
      <path d="M7 18.5 L1 22" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
      <path d="M7 19.5 L1 23" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  )
}

export default function Header({ backHref, backLabel }: HeaderProps) {
  const navigate = useNavigate()
  return (
    <header className="sticky top-0 z-50">
      {/* ── Main red bar ── */}
      <div className="bg-wf-red px-6 flex items-stretch">
        {/* WF brand lockup */}
        <div className="flex items-center gap-3 py-2.5 pr-6 border-r border-red-700/40">
          <div className="w-10 h-10 bg-wf-gold rounded flex items-center justify-center shrink-0">
            <StagecoachIcon className="w-8 h-6" />
          </div>
          <div>
            <p className="text-white text-[13px] font-bold tracking-widest leading-none uppercase">
              Wells Fargo
            </p>
            <p className="text-red-200 text-[10px] leading-none mt-0.5 tracking-wider font-medium uppercase">
              Latitude · Friction Intelligence
            </p>
          </div>
        </div>

        {/* Back nav */}
        {backHref && (
          <div className="flex items-center ml-4">
            <button
              onClick={() => navigate(backHref)}
              className="text-red-200 hover:text-white text-sm flex items-center gap-1.5 transition-colors"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
              {backLabel || 'Back'}
            </button>
          </div>
        )}

        <div className="flex-1" />

        {/* User */}
        <div className="flex items-center gap-3 py-2.5 pl-6 border-l border-red-700/40">
          <div className="text-right">
            <p className="text-white text-sm font-semibold leading-none">Sarah Chen</p>
            <p className="text-red-200 text-[10px] leading-none mt-0.5 tracking-wide">Premier Banking</p>
          </div>
          <div className="w-8 h-8 bg-white/15 border border-white/25 rounded-full flex items-center justify-center text-white text-xs font-bold">
            SC
          </div>
        </div>
      </div>

      {/* ── Navy sub-bar ── */}
      <div className="bg-wf-navy px-6 py-1.5 flex items-center justify-between">
        <nav className="flex items-center gap-1 text-xs">
          <span className="text-blue-300/70">Banker Tools</span>
          <span className="text-blue-500 mx-1">›</span>
          <span className="text-white/90 font-medium">
            {backHref ? (backLabel?.replace('Back to ', '') ?? 'Details') : 'Friction Intelligence Dashboard'}
          </span>
        </nav>
        <span className="text-[10px] text-blue-300/50 tracking-wide uppercase">
          Internal Use Only · Not for Customer Distribution
        </span>
      </div>
    </header>
  )
}
