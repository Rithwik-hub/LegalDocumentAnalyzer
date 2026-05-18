import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { motion } from 'framer-motion'
import toast from 'react-hot-toast'
import axios from 'axios'

export default function Home() {
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const navigate = useNavigate()

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0]
    if (!file) return

    if (!file.name.endsWith('.pdf') && !file.name.endsWith('.docx')) {
      toast.error('Only PDF and DOCX files are supported')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const uploadRes = await axios.post('/api/upload', formData)
      toast.success(`Uploaded: ${uploadRes.data.paragraph_count} paragraphs extracted`)

      setAnalyzing(true)
      const analysisRes = await axios.post(`/api/analyze/${uploadRes.data.doc_id}`)

      // Store results in sessionStorage for other pages
      sessionStorage.setItem('analysisResult', JSON.stringify(analysisRes.data))
      sessionStorage.setItem('docId', uploadRes.data.doc_id)

      toast.success('Analysis complete!')
      navigate('/dashboard')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Analysis failed')
    } finally {
      setUploading(false)
      setAnalyzing(false)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'], 'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  const loadSample = async (name) => {
    setAnalyzing(true)
    try {
      const res = await axios.post(`/api/analyze-sample/${name}`)
      sessionStorage.setItem('analysisResult', JSON.stringify(res.data))
      toast.success('Sample analyzed!')
      navigate('/dashboard')
    } catch (err) {
      toast.error('Failed to load sample')
    } finally {
      setAnalyzing(false)
    }
  }

  return (
    <div className="min-h-[calc(100vh-4rem)] flex flex-col items-center justify-center px-6">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="text-center mb-10"
      >
        <h1 className="text-5xl font-bold text-white mb-4">
          AI-Powered Legal Contract
          <span className="block text-indigo-400">Risk Analyzer</span>
        </h1>
        <p className="text-slate-400 text-lg max-w-2xl mx-auto">
          Upload a contract and get instant risk analysis with explainable AI,
          per-party scoring, severity assessment, and mitigation suggestions.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.2 }}
        className="w-full max-w-xl"
      >
        <div
          {...getRootProps()}
          className={`upload-zone glass-card p-12 text-center cursor-pointer transition-all ${
            isDragActive ? 'border-indigo-400 scale-[1.02]' : ''
          } ${uploading || analyzing ? 'pointer-events-none opacity-60' : ''}`}
        >
          <input {...getInputProps()} />
          {uploading ? (
            <div className="text-indigo-300">
              <div className="animate-spin w-10 h-10 border-3 border-indigo-400 border-t-transparent rounded-full mx-auto mb-4"></div>
              <p>Uploading document...</p>
            </div>
          ) : analyzing ? (
            <div className="text-indigo-300">
              <div className="animate-spin w-10 h-10 border-3 border-indigo-400 border-t-transparent rounded-full mx-auto mb-4"></div>
              <p>Analyzing with Legal-BERT...</p>
              <p className="text-sm text-slate-500 mt-2">This may take 10-15 seconds</p>
            </div>
          ) : (
            <>
              <div className="text-5xl mb-4">📄</div>
              <p className="text-white text-lg font-medium mb-2">
                {isDragActive ? 'Drop your contract here' : 'Drag & Drop your contract here'}
              </p>
              <p className="text-slate-500 text-sm">PDF or DOCX (max 10MB)</p>
              <button className="mt-4 px-6 py-2 bg-indigo-500 text-white rounded-lg hover:bg-indigo-600 transition">
                Browse Files
              </button>
            </>
          )}
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        className="mt-8 text-center"
      >
        <p className="text-slate-500 text-sm mb-3">Or try a sample contract:</p>
        <div className="flex gap-3 flex-wrap justify-center">
          {[
            { name: 'service_agreement', label: 'Service Agreement' },
            { name: 'nda', label: 'NDA' },
            { name: 'employment', label: 'Employment Contract' },
          ].map(sample => (
            <button
              key={sample.name}
              onClick={() => loadSample(sample.name)}
              className="px-4 py-2 bg-slate-700/50 border border-slate-600 text-slate-300 rounded-lg hover:bg-slate-600/50 hover:text-white transition text-sm"
            >
              {sample.label}
            </button>
          ))}
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.6 }}
        className="mt-12 glass-card p-6 max-w-2xl w-full"
      >
        <h3 className="text-white font-semibold mb-4">Features (Patent-Pending Technology)</h3>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-4 text-sm">
          {[
            { icon: '🧠', label: 'Legal-BERT Classification' },
            { icon: '📊', label: 'Severity Scoring' },
            { icon: '💡', label: 'Explainable AI (XAI)' },
            { icon: '⚖️', label: 'Per-Party Risk Analysis' },
            { icon: '🛡️', label: 'Mitigation Suggestions' },
            { icon: '📅', label: 'Temporal Risk Timeline' },
          ].map(f => (
            <div key={f.label} className="flex items-center gap-2 text-slate-300">
              <span>{f.icon}</span>
              <span>{f.label}</span>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  )
}
