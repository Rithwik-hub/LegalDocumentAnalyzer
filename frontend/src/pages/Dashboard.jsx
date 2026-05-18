import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Doughnut, Bar } from 'react-chartjs-2'
import { Chart as ChartJS, ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement } from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend, CategoryScale, LinearScale, BarElement)

const severityColors = { critical: '#ef4444', high: '#f97316', medium: '#eab308', low: '#22c55e' }
const categoryColors = {
  liability: '#ef4444', indemnity: '#f97316', termination: '#a855f7',
  ip_risk: '#3b82f6', non_compete: '#ec4899', confidentiality: '#06b6d4'
}

export default function Dashboard() {
  const [data, setData] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    const stored = sessionStorage.getItem('analysisResult')
    if (!stored) { navigate('/'); return }
    setData(JSON.parse(stored))
  }, [navigate])

  if (!data) return null

  const { summary, overall_risk_score, paragraphs, parties } = data

  const categoryData = {
    labels: Object.keys(summary.category_breakdown).map(k => k.replace('_', ' ').toUpperCase()),
    datasets: [{
      data: Object.values(summary.category_breakdown),
      backgroundColor: Object.keys(summary.category_breakdown).map(k => categoryColors[k] || '#6366f1'),
      borderWidth: 0,
    }]
  }

  const severityData = {
    labels: ['Critical', 'High', 'Medium', 'Low'],
    datasets: [{
      data: ['critical', 'high', 'medium', 'low'].map(s => summary.severity_breakdown[s] || 0),
      backgroundColor: ['#ef4444', '#f97316', '#eab308', '#22c55e'],
      borderWidth: 0,
      borderRadius: 6,
    }]
  }

  const riskyParagraphs = paragraphs.filter(p => p.category !== 'no_risk')
    .sort((a, b) => {
      const order = { critical: 0, high: 1, medium: 2, low: 3 }
      return (order[a.severity] || 4) - (order[b.severity] || 4)
    })

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      <motion.h1
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="text-3xl font-bold text-white mb-8"
      >
        Analysis Dashboard
      </motion.h1>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
        <SummaryCard
          label="Risk Score"
          value={`${overall_risk_score}/100`}
          color={overall_risk_score > 70 ? '#ef4444' : overall_risk_score > 40 ? '#f97316' : '#22c55e'}
        />
        <SummaryCard label="Risky Clauses" value={`${summary.risky_paragraphs}/${summary.total_paragraphs}`} color="#f97316" />
        <SummaryCard label="Critical Issues" value={summary.severity_breakdown.critical || 0} color="#ef4444" />
        <SummaryCard
          label="Imbalance"
          value={`${(parties?.imbalance_score * 100 || 0).toFixed(0)}%`}
          color="#a855f7"
          subtitle={parties?.imbalance_score > 0.5 ? 'One-sided' : 'Balanced'}
        />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="glass-card p-6">
          <h3 className="text-white font-semibold mb-4">Risk Category Breakdown</h3>
          <div className="w-64 h-64 mx-auto">
            <Doughnut data={categoryData} options={{ plugins: { legend: { labels: { color: '#94a3b8' } } } }} />
          </div>
        </div>
        <div className="glass-card p-6">
          <h3 className="text-white font-semibold mb-4">Severity Distribution</h3>
          <div className="h-64">
            <Bar data={severityData} options={{
              responsive: true, maintainAspectRatio: false,
              scales: { x: { ticks: { color: '#94a3b8' } }, y: { ticks: { color: '#94a3b8' }, beginAtZero: true } },
              plugins: { legend: { display: false } }
            }} />
          </div>
        </div>
      </div>

      {/* Flagged Paragraphs */}
      <div className="glass-card p-6">
        <h3 className="text-white font-semibold mb-4">Flagged Paragraphs ({riskyParagraphs.length})</h3>
        <div className="space-y-3 max-h-[600px] overflow-y-auto">
          {riskyParagraphs.map(para => (
            <div key={para.id} className={`risk-${para.severity} bg-slate-800/50 p-4 rounded-lg`}>
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase`}
                    style={{ backgroundColor: severityColors[para.severity] + '30', color: severityColors[para.severity] }}>
                    {para.severity}
                  </span>
                  <span className="text-sm text-slate-400">{para.category.replace('_', ' ')}</span>
                  <span className="text-sm text-slate-500">| Para {para.id}</span>
                </div>
                <span className="text-sm text-slate-400">{(para.confidence * 100).toFixed(0)}% confidence</span>
              </div>
              <p className="text-slate-300 text-sm line-clamp-2 mb-2">{para.text}</p>
              <p className="text-indigo-300 text-xs">{para.explanation}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

function SummaryCard({ label, value, color, subtitle }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card p-5"
    >
      <p className="text-slate-400 text-sm mb-1">{label}</p>
      <p className="text-2xl font-bold" style={{ color }}>{value}</p>
      {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
    </motion.div>
  )
}
