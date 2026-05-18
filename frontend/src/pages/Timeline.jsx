import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Line } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler } from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler)

const severityColors = { critical: '#ef4444', high: '#f97316', medium: '#eab308', low: '#22c55e' }

export default function Timeline() {
  const [data, setData] = useState(null)
  const navigate = useNavigate()

  useEffect(() => {
    const stored = sessionStorage.getItem('analysisResult')
    if (!stored) { navigate('/'); return }
    setData(JSON.parse(stored))
  }, [navigate])

  if (!data) return null

  const timeline = data.timeline || []

  // Build chart data from cumulative risk
  const chartData = {
    labels: timeline.map((_, i) => `Event ${i + 1}`),
    datasets: [{
      label: 'Cumulative Risk Exposure',
      data: timeline.map(t => t.cumulative_risk),
      borderColor: '#6366f1',
      backgroundColor: 'rgba(99, 102, 241, 0.1)',
      fill: true,
      tension: 0.3,
      pointRadius: 6,
      pointBackgroundColor: timeline.map(t => severityColors[t.severity]),
    }]
  }

  return (
    <div className="max-w-7xl mx-auto px-6 py-8">
      <h1 className="text-3xl font-bold text-white mb-8">Temporal Risk Timeline</h1>

      {timeline.length === 0 ? (
        <div className="glass-card p-12 text-center">
          <p className="text-slate-400 text-lg">No temporal events detected in this contract.</p>
          <p className="text-slate-500 text-sm mt-2">This module detects auto-renewals, notice deadlines, liability cap expiries, and other time-bound risks.</p>
        </div>
      ) : (
        <>
          {/* Risk curve chart */}
          <div className="glass-card p-6 mb-8">
            <h3 className="text-white font-semibold mb-4">Risk Exposure Over Time</h3>
            <div className="h-64">
              <Line data={chartData} options={{
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                  x: { ticks: { color: '#94a3b8' }, grid: { color: '#1e293b' } },
                  y: { ticks: { color: '#94a3b8' }, grid: { color: '#1e293b' }, beginAtZero: true }
                },
                plugins: { legend: { labels: { color: '#94a3b8' } } }
              }} />
            </div>
          </div>

          {/* Event list */}
          <div className="glass-card p-6">
            <h3 className="text-white font-semibold mb-4">Key Temporal Events</h3>
            <div className="relative">
              {/* Timeline line */}
              <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-slate-700"></div>

              <div className="space-y-6">
                {timeline.map((event, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.1 }}
                    className="flex gap-4 items-start"
                  >
                    {/* Dot */}
                    <div className="relative z-10 w-12 h-12 rounded-full flex items-center justify-center shrink-0"
                      style={{ backgroundColor: severityColors[event.severity] + '30' }}>
                      <span className="text-lg">📅</span>
                    </div>

                    {/* Content */}
                    <div className={`flex-1 risk-${event.severity} bg-slate-800/50 p-4 rounded-lg`}>
                      <div className="flex items-center justify-between mb-2">
                        <h4 className="text-white font-medium text-sm">{event.event}</h4>
                        <span className="px-2 py-0.5 rounded text-xs font-bold"
                          style={{ backgroundColor: severityColors[event.severity] + '30', color: severityColors[event.severity] }}>
                          +{event.risk_delta} risk
                        </span>
                      </div>
                      <p className="text-slate-400 text-xs">Type: {event.risk_type.replace('_', ' ')}</p>
                      {event.context && (
                        <p className="text-slate-500 text-xs mt-2 italic">"{event.context.slice(0, 150)}..."</p>
                      )}
                    </div>
                  </motion.div>
                ))}
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  )
}
