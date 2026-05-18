import { useState } from 'react'
import { motion } from 'framer-motion'
import axios from 'axios'
import toast from 'react-hot-toast'

const severityColors = { critical: '#ef4444', high: '#f97316', medium: '#eab308', low: '#22c55e' }

const SAMPLES = [
  { name: 'service_agreement', label: 'Service Agreement' },
  { name: 'nda', label: 'NDA' },
  { name: 'employment', label: 'Employment Contract' },
]

export default function Compare() {
  const [selected, setSelected] = useState(['service_agreement', 'nda'])
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const toggleDoc = (name) => {
    setSelected(prev =>
      prev.includes(name) ? prev.filter(n => n !== name) : [...prev, name]
    )
  }

  const runComparison = async () => {
    if (selected.length < 2) {
      toast.error('Select at least 2 documents to compare')
      return
    }
    setLoading(true)
    try {
      const res = await axios.post('/api/compare', { sample_names: selected })
      setResult(res.data)
      toast.success('Comparison complete!')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Comparison failed')
    }
    setLoading(false)
  }

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      <h1 className="text-3xl font-bold text-white mb-2">Document Comparison</h1>
      <p className="text-slate-400 mb-6">Compare risk profiles across multiple contracts side-by-side</p>

      {/* Document selection */}
      <div className="glass-card p-6 mb-6">
        <h3 className="text-white font-semibold mb-3">Select Documents to Compare</h3>
        <div className="flex flex-wrap gap-3 mb-4">
          {SAMPLES.map(s => (
            <button
              key={s.name}
              onClick={() => toggleDoc(s.name)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                selected.includes(s.name)
                  ? 'bg-indigo-600 text-white ring-2 ring-indigo-400'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              {selected.includes(s.name) && '✓ '}{s.label}
            </button>
          ))}
        </div>
        <button
          onClick={runComparison}
          disabled={loading || selected.length < 2}
          className="px-6 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white rounded-lg font-medium transition-all"
        >
          {loading ? 'Analyzing...' : `Compare ${selected.length} Documents`}
        </button>
      </div>

      {/* Results */}
      {result && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          {/* Recommendation */}
          <div className="glass-card p-6 mb-6 border border-indigo-500/30">
            <h3 className="text-white font-semibold mb-2">Recommendation</h3>
            <p className="text-indigo-300 leading-relaxed">{result.recommendation}</p>
          </div>

          {/* Summary cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            {Object.entries(result.summary.document_scores).map(([docId, info]) => (
              <div key={docId} className="glass-card p-5">
                <h4 className="text-white font-medium mb-2">{info.name}</h4>
                <div className="flex items-end gap-2 mb-3">
                  <span className={`text-3xl font-bold ${
                    info.overall_risk > 60 ? 'text-red-400' :
                    info.overall_risk > 30 ? 'text-yellow-400' : 'text-green-400'
                  }`}>{info.overall_risk}</span>
                  <span className="text-slate-500 text-sm mb-1">/100 risk</span>
                </div>
                <div className="space-y-1 text-xs text-slate-400">
                  <p>Risky clauses: {info.risky_clauses}</p>
                  <p>Critical: {info.critical_count} | High: {info.high_count}</p>
                  <p>Categories won: {info.categories_won}</p>
                </div>
              </div>
            ))}
          </div>

          {/* Category-by-category comparison */}
          <h3 className="text-white font-semibold text-xl mb-4">Clause-by-Clause Comparison</h3>
          <div className="space-y-4">
            {result.comparisons.map((comp, i) => (
              <div key={i} className="glass-card p-5">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-white font-medium">{comp.category_label}</h4>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-500">Similarity:</span>
                    <span className={`text-xs font-medium ${
                      comp.similarity_score > 0.7 ? 'text-green-400' :
                      comp.similarity_score > 0.4 ? 'text-yellow-400' : 'text-red-400'
                    }`}>{(comp.similarity_score * 100).toFixed(0)}%</span>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-3">
                  {comp.clauses.map((clause, j) => (
                    <div key={j} className={`p-3 rounded-lg border ${
                      comp.better_document === clause.doc_id
                        ? 'border-green-600/40 bg-green-900/10'
                        : 'border-slate-700 bg-slate-800/30'
                    }`}>
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-slate-300 text-xs font-medium">{clause.doc_name}</span>
                        <span className="px-1.5 py-0.5 rounded text-xs"
                          style={{ backgroundColor: severityColors[clause.severity] + '30', color: severityColors[clause.severity] }}>
                          {clause.severity}
                        </span>
                      </div>
                      <p className="text-slate-400 text-xs leading-relaxed line-clamp-4">{clause.text}</p>
                      <p className="text-slate-600 text-xs mt-1">{clause.clause_count} clause(s) in this category</p>
                      {comp.better_document === clause.doc_id && (
                        <span className="inline-block mt-2 text-xs text-green-400 font-medium">✓ Better terms</span>
                      )}
                    </div>
                  ))}
                </div>

                <p className="text-sm text-slate-300 italic">{comp.verdict}</p>
              </div>
            ))}
          </div>
        </motion.div>
      )}
    </div>
  )
}
