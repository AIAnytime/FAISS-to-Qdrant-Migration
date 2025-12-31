import { useState, useEffect } from 'react'
import './SearchComparison.css'

const API_BASE = 'http://localhost:8000'

function SearchComparison() {
  const [query, setQuery] = useState(() => {
    return sessionStorage.getItem('searchQuery') || ''
  })
  const [results, setResults] = useState(() => {
    const saved = sessionStorage.getItem('searchResults')
    return saved ? JSON.parse(saved) : null
  })
  const [loading, setLoading] = useState(false)
  const [minLength, setMinLength] = useState('')
  const [maxLength, setMaxLength] = useState('')

  useEffect(() => {
    sessionStorage.setItem('searchQuery', query)
  }, [query])

  useEffect(() => {
    if (results) {
      sessionStorage.setItem('searchResults', JSON.stringify(results))
    }
  }, [results])

  const handleSearch = async () => {
    if (!query.trim()) return

    setLoading(true)
    try {
      const params = {
        query: query,
        k: 5
      }
      
      if (minLength) params.min_length = parseInt(minLength)
      if (maxLength) params.max_length = parseInt(maxLength)

      const res = await fetch(`${API_BASE}/search/compare`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params)
      })
      
      const data = await res.json()
      setResults(data)
    } catch (err) {
      console.error('Search failed:', err)
      alert('Search failed. Make sure the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  return (
    <div className="search-comparison">
      <div className="search-header">
        <h2>Performance Comparison</h2>
        <p>Compare FAISS and Qdrant search performance side-by-side</p>
      </div>

      <div className="search-controls">
        <div className="search-input-group">
          <input
            type="text"
            placeholder="Enter your search query..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={handleKeyPress}
            className="search-input"
          />
          <button 
            onClick={handleSearch}
            disabled={loading || !query.trim()}
            className="btn-primary"
          >
            {loading ? 'Searching...' : 'Search Both'}
          </button>
        </div>

        <div className="filter-controls">
          <div className="filter-group">
            <label>Min Length:</label>
            <input
              type="number"
              placeholder="e.g., 50"
              value={minLength}
              onChange={(e) => setMinLength(e.target.value)}
              className="filter-input-small"
            />
          </div>
          <div className="filter-group">
            <label>Max Length:</label>
            <input
              type="number"
              placeholder="e.g., 200"
              value={maxLength}
              onChange={(e) => setMaxLength(e.target.value)}
              className="filter-input-small"
            />
          </div>
        </div>
      </div>

      {results && (
        <div className="results-container">
          <div className="performance-stats">
            <div className="stat-box">
              <div className="stat-label">FAISS Search Time</div>
              <div className="stat-value">{results.faiss_time_ms.toFixed(2)} ms</div>
            </div>
            <div className="stat-box">
              <div className="stat-label">Qdrant Search Time</div>
              <div className="stat-value">{results.qdrant_time_ms.toFixed(2)} ms</div>
            </div>
            <div className="stat-box">
              <div className="stat-label">Performance Difference</div>
              <div className="stat-value">
                {(results.qdrant_time_ms / results.faiss_time_ms).toFixed(1)}x
              </div>
            </div>
          </div>

          <div className="comparison-grid">
            <div className="results-column">
              <h3>FAISS Results</h3>
              <p className="results-subtitle">Library-based vector search</p>
              {results.faiss_results.map((result, idx) => (
                <div key={idx} className="result-card">
                  <div className="result-header">
                    <span className="result-rank">#{idx + 1}</span>
                    <span className="result-score">Score: {result.score.toFixed(4)}</span>
                  </div>
                  <div className="result-text">{result.text}</div>
                  <div className="result-meta">
                    ID: {result.id} | Length: {result.text_length} chars
                  </div>
                </div>
              ))}
            </div>

            <div className="results-column">
              <h3>Qdrant Results</h3>
              <p className="results-subtitle">Database-based vector search with metadata</p>
              {results.qdrant_results.map((result, idx) => (
                <div key={idx} className="result-card">
                  <div className="result-header">
                    <span className="result-rank">#{idx + 1}</span>
                    <span className="result-score">Score: {result.score.toFixed(4)}</span>
                  </div>
                  <div className="result-text">{result.text}</div>
                  <div className="result-meta">
                    ID: {result.id} | Length: {result.text_length} chars
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {!results && (
        <div className="no-results">
          <p>Enter a query and click "Search Both" to compare FAISS and Qdrant performance</p>
        </div>
      )}
    </div>
  )
}

export default SearchComparison
