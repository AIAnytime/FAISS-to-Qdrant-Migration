import { useState, useEffect } from 'react'
import './MigrationWorkflow.css'

const API_BASE = 'http://localhost:8000'

function MigrationWorkflow() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(false)
  const [status, setStatus] = useState(() => {
    return sessionStorage.getItem('migrationStatus') || 'ready'
  })
  const [logs, setLogs] = useState(() => {
    const saved = sessionStorage.getItem('migrationLogs')
    return saved ? JSON.parse(saved) : []
  })

  useEffect(() => {
    sessionStorage.setItem('migrationStatus', status)
  }, [status])

  useEffect(() => {
    sessionStorage.setItem('migrationLogs', JSON.stringify(logs))
  }, [logs])

  const addLog = (message, type = 'info') => {
    const timestamp = new Date().toLocaleTimeString()
    setLogs(prev => [...prev, { timestamp, message, type }])
  }

  const fetchStats = async () => {
    try {
      const res = await fetch(`${API_BASE}/stats`)
      const data = await res.json()
      setStats(data)
      addLog(`Stats loaded: ${data.faiss_indexed} FAISS vectors, ${data.qdrant_indexed} Qdrant vectors`, 'success')
    } catch (err) {
      addLog(`Error fetching stats: ${err.message}`, 'error')
    }
  }

  useEffect(() => {
    fetchStats()
  }, [])

  const handleDataGeneration = async () => {
    setLoading(true)
    addLog('Starting data generation...', 'info')
    addLog('Loading SentenceTransformer model (all-MiniLM-L6-v2)...', 'info')
    
    try {
      const res = await fetch(`${API_BASE}/workflow/generate-data`, {
        method: 'POST'
      })
      const data = await res.json()
      
      if (data.success) {
        addLog(`Generated ${data.details.count} passages with ${data.details.dimension} dimensions`, 'success')
        addLog('Saved embeddings.npy and passages.csv', 'success')
        setStatus('data_ready')
        await fetchStats()
      } else {
        addLog(`Error: ${data.message}`, 'error')
      }
    } catch (err) {
      addLog(`Failed to generate data: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleFaissIndexing = async () => {
    setLoading(true)
    addLog('Building FAISS index...', 'info')
    addLog('Loading embeddings from disk...', 'info')
    
    try {
      const res = await fetch(`${API_BASE}/workflow/build-faiss`, {
        method: 'POST'
      })
      const data = await res.json()
      
      if (data.success) {
        addLog(`FAISS IndexFlatL2 created with ${data.details.vectors} vectors`, 'success')
        addLog(`Vector dimension: ${data.details.dimension}`, 'info')
        addLog('Index saved to my_index.faiss', 'success')
        setStatus('faiss_ready')
        await fetchStats()
      } else {
        addLog(`Error: ${data.message}`, 'error')
      }
    } catch (err) {
      addLog(`Failed to build FAISS index: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleQdrantMigration = async () => {
    setLoading(true)
    addLog('Starting Qdrant migration...', 'info')
    addLog('Creating collection "ms_marco_passages"...', 'info')
    addLog('Configuring COSINE distance and HNSW index...', 'info')
    
    try {
      const res = await fetch(`${API_BASE}/workflow/migrate-qdrant`, {
        method: 'POST'
      })
      const data = await res.json()
      
      if (data.success) {
        addLog('Collection created successfully', 'success')
        addLog(`Uploaded ${data.details.vectors} vectors with metadata`, 'success')
        addLog('Migration complete! Qdrant is ready for production use', 'success')
        setStatus('migrated')
        await fetchStats()
      } else {
        addLog(`Error: ${data.message}`, 'error')
      }
    } catch (err) {
      addLog(`Failed to migrate to Qdrant: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  const resetWorkflow = async () => {
    setLoading(true)
    addLog('Resetting workflow...', 'info')
    
    try {
      const res = await fetch(`${API_BASE}/workflow/reset`, {
        method: 'POST'
      })
      const data = await res.json()
      
      if (data.success) {
        addLog('Deleted files: ' + data.details.deleted_files.join(', '), 'success')
        addLog('Workflow reset complete', 'success')
        setStatus('ready')
        await fetchStats()
      } else {
        addLog(`Error: ${data.message}`, 'error')
      }
    } catch (err) {
      addLog(`Failed to reset: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="workflow">
      <div className="workflow-header">
        <h2>Migration Steps</h2>
        <button onClick={resetWorkflow} className="btn-secondary">Reset Workflow</button>
      </div>

      <div className="stats-grid">
        {stats && (
          <>
            <div className="stat-card">
              <div className="stat-label">FAISS Vectors</div>
              <div className="stat-value">{stats.faiss_indexed}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Qdrant Vectors</div>
              <div className="stat-value">{stats.qdrant_indexed}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Model</div>
              <div className="stat-value">{stats.model_name}</div>
            </div>
            <div className="stat-card">
              <div className="stat-label">Vector Dimension</div>
              <div className="stat-value">{stats.vector_dimension}</div>
            </div>
          </>
        )}
      </div>

      <div className="steps">
        <div className={`step ${status === 'ready' ? 'active' : status !== 'ready' ? 'completed' : ''}`}>
          <div className="step-header">
            <span className="step-number">1</span>
            <h3>Generate Sample Data</h3>
          </div>
          <p>Load sample passages and generate embeddings using sentence-transformers</p>
          <button 
            onClick={handleDataGeneration}
            disabled={loading || status !== 'ready'}
            className="btn-primary"
          >
            {status !== 'ready' ? 'Data Generated' : 'Generate Data'}
          </button>
        </div>

        <div className={`step ${status === 'data_ready' ? 'active' : status === 'faiss_ready' || status === 'migrated' ? 'completed' : ''}`}>
          <div className="step-header">
            <span className="step-number">2</span>
            <h3>Build FAISS Index</h3>
          </div>
          <p>Create FAISS IndexFlatL2 for exact similarity search</p>
          <button 
            onClick={handleFaissIndexing}
            disabled={loading || status !== 'data_ready'}
            className="btn-primary"
          >
            {status === 'faiss_ready' || status === 'migrated' ? 'Index Built' : 'Build FAISS Index'}
          </button>
        </div>

        <div className={`step ${status === 'faiss_ready' ? 'active' : status === 'migrated' ? 'completed' : ''}`}>
          <div className="step-header">
            <span className="step-number">3</span>
            <h3>Migrate to Qdrant</h3>
          </div>
          <p>Upload vectors to Qdrant with metadata for production-ready vector search</p>
          <button 
            onClick={handleQdrantMigration}
            disabled={loading || status !== 'faiss_ready'}
            className="btn-primary"
          >
            {status === 'migrated' ? 'Migration Complete' : 'Migrate to Qdrant'}
          </button>
        </div>
      </div>

      <div className="logs">
        <h3>Activity Log</h3>
        <div className="log-content">
          {logs.map((log, idx) => (
            <div key={idx} className={`log-entry log-${log.type}`}>
              <span className="log-time">{log.timestamp}</span>
              <span className="log-message">{log.message}</span>
            </div>
          ))}
          {logs.length === 0 && <p className="log-empty">No activity yet</p>}
        </div>
      </div>
    </div>
  )
}

export default MigrationWorkflow
