import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import DocumentView from './pages/DocumentView'
import PartyView from './pages/PartyView'
import Timeline from './pages/Timeline'
import Compare from './pages/Compare'
import Navbar from './components/Navbar'
import './App.css'

function App() {
  return (
    <Router>
      <div className="min-h-screen">
        <Navbar />
        <main className="pt-16">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/document" element={<DocumentView />} />
            <Route path="/parties" element={<PartyView />} />
            <Route path="/timeline" element={<Timeline />} />
            <Route path="/compare" element={<Compare />} />
          </Routes>
        </main>
        <Toaster position="bottom-right" />
      </div>
    </Router>
  )
}

export default App
