import { useState, useEffect } from 'react'
import './App.css'
import DataViewer from './components/DataViewer'
import MigrationWorkflow from './components/MigrationWorkflow'
import SearchComparison from './components/SearchComparison'

function App() {
  const [activeTab, setActiveTab] = useState(() => {
    return sessionStorage.getItem('activeTab') || 'workflow'
  })

  useEffect(() => {
    sessionStorage.setItem('activeTab', activeTab)
  }, [activeTab])

  return (
    <div className="app">
      <header className="header">
        <h1>FAISS to Qdrant Migration Demo</h1>
        <p>Vector Search Upgrade: From Library to Database</p>
      </header>

      <nav className="tabs">
        <button 
          className={activeTab === 'workflow' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('workflow')}
        >
          Vector DB Migration
        </button>
        <button 
          className={activeTab === 'data' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('data')}
        >
          Sample Data
        </button>
        <button 
          className={activeTab === 'search' ? 'tab active' : 'tab'}
          onClick={() => setActiveTab('search')}
        >
          Search Comparison
        </button>
      </nav>

      <main className="content">
        {activeTab === 'workflow' && <MigrationWorkflow />}
        {activeTab === 'data' && <DataViewer />}
        {activeTab === 'search' && <SearchComparison />}
      </main>
    </div>
  )
}

export default App
