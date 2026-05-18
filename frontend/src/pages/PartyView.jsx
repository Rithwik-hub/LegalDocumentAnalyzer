import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'

export default function PartyView() {
  const [data, setData] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    const stored = sessionStorage.getItem('analysisResult')
    if (!stored) { navigate('/'); return }
    setData(JSON.parse(stored))
  }, [navigate])

  if (!data || !data.parties) return null

  const { parties, paragraphs } = data
  const partyA = parties.party_a
  const partyB = parties.party_b

  const getPartyClauses = (partyKey) => {
    return paragraphs.filter(p => p.risk_bearer === partyKey && p.category !== 'no_risk')
  }

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      <h1 className="text-3xl font-bold text-white mb-8">Per-Party Risk Analysis</h1>

      {/* Party comparison cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <PartyCard party={partyA} color="#3b82f6" label="Party A" />
        <PartyCard party={partyB} color="#8b5cf6" label="Party B" />
      </div>

      {/* Imbalance meter */}
      <div className="glass-card p-6 mb-8">
        <h3 className="text-white font-semibold mb-4">Contract Imbalance Meter</h3>
        <div className="relative h-8 bg-slate-700 rounded-full overflow-hidden mb-3">
          <div className="absolute inset-0 flex">
            <div className="h-full bg-blue-500/30" style={{ width: `${(1 - parties.imbalance_score) * 50}%` }}></div>
            <div className="h-full flex-1"></div>
            <div className="h-full bg-purple-500/30" style={{ width: `${parties.imbalance_score * 50}%` }}></div>
          </div>
          <div
            className="absolute top-0 h-full w-1 bg-white"
            style={{ left: `${50 + (parties.imbalance_score * 50 * (partyB.risk_score > partyA.risk_score ? 1 : -1))}%` }}
          ></div>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-blue-400">{partyA.name} favored</span>
          <span className="text-slate-400">Balanced</span>
          <span className="text-purple-400">{partyB.name} bears more risk</span>
        </div>
        <p className="text-center text-slate-300 mt-3 text-sm">{parties.imbalance_description}</p>
      </div>

      {/* Party B risk breakdown (usually the one bearing more) */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <ClauseList title={`${partyA.name} Risk Clauses`} clauses={getPartyClauses('party_a')} color="#3b82f6" />
        <ClauseList title={`${partyB.name} Risk Clauses`} clauses={getPartyClauses('party_b')} color="#8b5cf6" />
      </div>
    </div>
  )
}

function PartyCard({ party, color, label }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card p-6"
    >
      <div className="flex items-center gap-3 mb-4">
        <div className="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold"
          style={{ backgroundColor: color + '40' }}>
          {label.slice(-1)}
        </div>
        <div>
          <p className="text-white font-semibold">{party.name}</p>
          <p className="text-slate-400 text-sm">{party.role}</p>
        </div>
      </div>
      <div className="space-y-3">
        <div>
          <p className="text-slate-400 text-sm">Risk Score</p>
          <p className="text-2xl font-bold" style={{ color }}>{party.risk_score}</p>
        </div>
        <div>
          <p className="text-slate-400 text-sm">Obligations bearing risk</p>
          <p className="text-white text-lg">{party.obligations}</p>
        </div>
        <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
          <div className="h-full rounded-full" style={{ width: `${Math.min(100, party.risk_score)}%`, backgroundColor: color }}></div>
        </div>
      </div>
    </motion.div>
  )
}

function ClauseList({ title, clauses, color }) {
  const severityColors = { critical: '#ef4444', high: '#f97316', medium: '#eab308', low: '#22c55e' }

  return (
    <div className="glass-card p-6 max-h-96 overflow-y-auto">
      <h3 className="text-white font-semibold mb-4" style={{ color }}>{title}</h3>
      {clauses.length === 0 ? (
        <p className="text-slate-500 text-sm">No risk clauses for this party</p>
      ) : (
        <div className="space-y-2">
          {clauses.map(c => (
            <div key={c.id} className={`risk-${c.severity} bg-slate-800/50 p-3 rounded-lg`}>
              <div className="flex items-center gap-2 mb-1">
                <span className="px-1.5 py-0.5 rounded text-xs font-bold uppercase"
                  style={{ backgroundColor: severityColors[c.severity] + '30', color: severityColors[c.severity] }}>
                  {c.severity}
                </span>
                <span className="text-xs text-slate-400">{c.category.replace('_', ' ')}</span>
              </div>
              <p className="text-slate-300 text-xs line-clamp-2">{c.text}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
