import { Link, useLocation } from 'react-router-dom'

const navLinks = [
  { path: '/', label: 'Upload' },
  { path: '/dashboard', label: 'Dashboard' },
  { path: '/document', label: 'Document' },
  { path: '/parties', label: 'Parties' },
  { path: '/timeline', label: 'Timeline' },
  { path: '/compare', label: 'Compare' },
]

export default function Navbar() {
  const location = useLocation()

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass-card border-0 border-b border-indigo-500/20 rounded-none">
      <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 no-underline">
          <div className="w-8 h-8 bg-indigo-500 rounded-lg flex items-center justify-center text-white font-bold text-sm">
            LR
          </div>
          <span className="text-white font-semibold text-lg">LegalRisk AI</span>
        </Link>

        <div className="flex items-center gap-1">
          {navLinks.map(link => (
            <Link
              key={link.path}
              to={link.path}
              className={`px-3 py-1.5 rounded-lg text-sm no-underline transition-colors ${
                location.pathname === link.path
                  ? 'bg-indigo-500/20 text-indigo-300'
                  : 'text-slate-400 hover:text-white hover:bg-slate-700/50'
              }`}
            >
              {link.label}
            </Link>
          ))}
        </div>
      </div>
    </nav>
  )
}
