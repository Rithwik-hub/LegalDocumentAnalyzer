import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'

const severityColors = { critical: '#ef4444', high: '#f97316', medium: '#eab308', low: '#22c55e' }

export default function DocumentView() {
  const [data, setData] = useState(null)
  const [selectedPara, setSelectedPara] = useState(null)
  const [activeTab, setActiveTab] = useState('explain')
  const navigate = useNavigate()

  useEffect(() => {
    const stored = sessionStorage.getItem('analysisResult')
    if (!stored) { navigate('/'); return }
    setData(JSON.parse(stored))
  }, [navigate])

  if (!data) return null

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      <h1 className="text-3xl font-bold text-white mb-6">Document Analysis</h1>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
        {/* Document text - left panel */}
        <div className="lg:col-span-3 glass-card p-6 max-h-[80vh] overflow-y-auto">
          <h3 className="text-white font-semibold mb-4">Contract Text</h3>
          <div className="space-y-3">
            {data.paragraphs.map(para => (
              <div
                key={para.id}
                onClick={() => { setSelectedPara(para); setActiveTab('explain') }}
                className={`p-3 rounded-lg cursor-pointer transition-all text-sm ${
                  para.category !== 'no_risk'
                    ? `risk-${para.severity} bg-slate-800/60 hover:bg-slate-700/60`
                    : 'bg-slate-900/30 hover:bg-slate-800/40'
                } ${selectedPara?.id === para.id ? 'ring-2 ring-indigo-400' : ''}`}
              >
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs text-slate-500">#{para.id}</span>
                  {para.category !== 'no_risk' && (
                    <span className="px-1.5 py-0.5 rounded text-xs"
                      style={{ backgroundColor: severityColors[para.severity] + '30', color: severityColors[para.severity] }}>
                      {para.severity}
                    </span>
                  )}
                </div>
                <p className="text-slate-300 leading-relaxed">
                  {para.category !== 'no_risk'
                    ? <HighlightedText text={para.text} tokens={para.highlighted_tokens || []} severity={para.severity} />
                    : para.text
                  }
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Right panel with tabs */}
        <div className="lg:col-span-2">
          <div className="glass-card p-6 sticky top-24 max-h-[80vh] overflow-y-auto">
            {selectedPara && selectedPara.category !== 'no_risk' ? (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} key={selectedPara.id}>
                {/* Tabs */}
                <div className="flex gap-1 mb-4 bg-slate-800/50 rounded-lg p-1">
                  {['explain', 'rewrite', 'playbook'].map(tab => (
                    <button
                      key={tab}
                      onClick={() => setActiveTab(tab)}
                      className={`flex-1 px-3 py-1.5 rounded-md text-xs font-medium transition-all ${
                        activeTab === tab ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      {tab === 'explain' ? '🔍 Explain' : tab === 'rewrite' ? '✏️ Rewrite' : '📋 Playbook'}
                    </button>
                  ))}
                </div>

                <AnimatePresence mode="wait">
                  {activeTab === 'explain' && <ExplainPanel para={selectedPara} key="explain" />}
                  {activeTab === 'rewrite' && <RewritePanel para={selectedPara} key="rewrite" />}
                  {activeTab === 'playbook' && <PlaybookPanel para={selectedPara} key="playbook" />}
                </AnimatePresence>
              </motion.div>
            ) : (
              <div className="text-center text-slate-500 py-12">
                <p className="text-4xl mb-4">👈</p>
                <p>Click on a highlighted paragraph to see its risk explanation</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

function ExplainPanel({ para }) {
  return (
    <motion.div initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="space-y-4">
      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Category</p>
        <p className="text-white font-medium">{para.category.replace('_', ' ').toUpperCase()}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Severity</p>
        <span className="px-2 py-1 rounded text-sm font-bold uppercase"
          style={{ backgroundColor: severityColors[para.severity] + '30', color: severityColors[para.severity] }}>
          {para.severity}
        </span>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Confidence</p>
        <p className="text-white">{(para.confidence * 100).toFixed(1)}%</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Why Flagged</p>
        <p className="text-indigo-300 text-sm leading-relaxed">{para.explanation}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Key Triggers (Attention Weights)</p>
        <div className="flex flex-wrap gap-1.5 mt-1">
          {(para.highlighted_tokens || []).slice(0, 8).map((t, i) => (
            <span key={i} className="px-2 py-0.5 bg-red-500/20 text-red-300 rounded text-xs">
              {t.token} <span className="text-red-500">{(t.weight * 100).toFixed(0)}%</span>
            </span>
          ))}
        </div>
      </div>

      {para.risk_bearer && (
        <div>
          <p className="text-slate-400 text-xs uppercase mb-1">Risk Bearer</p>
          <p className="text-purple-300 font-medium">{para.risk_bearer.replace('_', ' ').toUpperCase()}</p>
        </div>
      )}

      {para.mitigation_suggestions?.length > 0 && (
        <div>
          <p className="text-slate-400 text-xs uppercase mb-2">Safer Alternatives</p>
          <div className="space-y-2">
            {para.mitigation_suggestions.map((s, i) => (
              <div key={i} className="bg-green-900/20 border border-green-700/30 p-3 rounded-lg">
                <p className="text-green-300 text-xs mb-1">{s.description} ({(s.similarity * 100).toFixed(0)}% similar)</p>
                <p className="text-slate-300 text-xs leading-relaxed">{s.text}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  )
}

function RewritePanel({ para }) {
  const rewrite = para.rewrite
  if (!rewrite?.has_rewrite) {
    return <p className="text-slate-500 text-sm">No rewrite available for low-risk clauses.</p>
  }

  return (
    <motion.div initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="space-y-4">
      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Risk Reduction</p>
        <div className="flex items-center gap-3">
          <span className="px-2 py-1 rounded text-xs font-bold"
            style={{ backgroundColor: severityColors[rewrite.original_severity] + '30', color: severityColors[rewrite.original_severity] }}>
            {rewrite.original_severity}
          </span>
          <span className="text-slate-500">→</span>
          <span className="px-2 py-1 rounded text-xs font-bold"
            style={{ backgroundColor: severityColors[rewrite.projected_severity] + '30', color: severityColors[rewrite.projected_severity] }}>
            {rewrite.projected_severity}
          </span>
          <span className="text-green-400 text-xs ml-2">↓ {rewrite.risk_reduction}</span>
        </div>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Changes Made</p>
        <ul className="space-y-1">
          {rewrite.changes_summary.map((c, i) => (
            <li key={i} className="text-green-300 text-xs flex items-start gap-1.5">
              <span className="text-green-500 mt-0.5">✓</span> {c}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Suggested Rewrite</p>
        <div className="bg-green-900/20 border border-green-700/30 p-3 rounded-lg">
          <p className="text-green-200 text-sm leading-relaxed">{rewrite.rewritten}</p>
        </div>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Explanation</p>
        <p className="text-indigo-300 text-xs leading-relaxed">{rewrite.explanation}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Principles Applied</p>
        <ul className="space-y-1">
          {rewrite.principles_applied.map((p, i) => (
            <li key={i} className="text-slate-300 text-xs">• {p}</li>
          ))}
        </ul>
      </div>
    </motion.div>
  )
}

function PlaybookPanel({ para }) {
  const pb = para.playbook
  if (!pb?.has_playbook) {
    return <p className="text-slate-500 text-sm">No playbook available for low-risk clauses.</p>
  }

  return (
    <motion.div initial={{ opacity: 0, x: 10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="space-y-4">
      <div className={`p-3 rounded-lg border ${
        para.severity === 'critical' ? 'bg-red-900/20 border-red-700/40' :
        para.severity === 'high' ? 'bg-orange-900/20 border-orange-700/40' :
        'bg-yellow-900/20 border-yellow-700/40'
      }`}>
        <p className="text-xs font-bold text-white mb-1">{pb.negotiation_priority}</p>
        <p className="text-xs text-slate-300">{pb.urgency}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Recommended Tone</p>
        <p className="text-white text-sm capitalize">{pb.recommended_tone}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-1">Position Assessment</p>
        <p className="text-amber-300 text-xs leading-relaxed">{pb.position_assessment}</p>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Why This Is Problematic</p>
        <ul className="space-y-1">
          {pb.why_problematic.map((w, i) => (
            <li key={i} className="text-red-300 text-xs flex items-start gap-1.5">
              <span className="text-red-500 mt-0.5">⚠</span> {w}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">What to Ask For</p>
        <ul className="space-y-1">
          {pb.what_to_ask_for.map((a, i) => (
            <li key={i} className="text-green-300 text-xs flex items-start gap-1.5">
              <span className="text-green-500 mt-0.5">→</span> {a}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Fallback Positions</p>
        <ul className="space-y-1">
          {pb.fallback_positions.map((f, i) => (
            <li key={i} className="text-blue-300 text-xs flex items-start gap-1.5">
              <span className="text-blue-500 mt-0.5">↩</span> {f}
            </li>
          ))}
        </ul>
      </div>

      <div>
        <p className="text-slate-400 text-xs uppercase mb-2">Talking Points</p>
        <ul className="space-y-1.5">
          {pb.talking_points.map((t, i) => (
            <li key={i} className="text-slate-200 text-xs italic bg-slate-800/50 p-2 rounded">
              "{t}"
            </li>
          ))}
        </ul>
      </div>

      <div className="border-t border-slate-700 pt-3">
        <p className="text-slate-400 text-xs uppercase mb-1">Walk-Away Threshold</p>
        <p className="text-red-300 text-xs leading-relaxed">{pb.walk_away_threshold}</p>
      </div>
    </motion.div>
  )
}

function HighlightedText({ text, tokens, severity }) {
  if (!tokens.length) return text

  let result = text
  const highlightClass = `highlight-${severity}`

  tokens.slice(0, 5).forEach(t => {
    const regex = new RegExp(`\\b(${t.token.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})\\b`, 'gi')
    result = result.replace(regex, `<mark class="${highlightClass}"><strong>$1</strong></mark>`)
  })

  return <span dangerouslySetInnerHTML={{ __html: result }} />
}
