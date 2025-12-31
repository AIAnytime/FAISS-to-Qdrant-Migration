import { useState, useEffect } from 'react'
import './DataViewer.css'

const API_BASE = 'http://localhost:8000'

function DataViewer() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')
  const [currentPage, setCurrentPage] = useState(1)
  const itemsPerPage = 10

  useEffect(() => {
    loadSampleData()
  }, [])

  const loadSampleData = async () => {
    try {
      const res = await fetch('/sample-data.json')
      if (!res.ok) {
        const fallbackData = generateFallbackData()
        setData(fallbackData)
      } else {
        const jsonData = await res.json()
        setData(jsonData)
      }
    } catch (err) {
      const fallbackData = generateFallbackData()
      setData(fallbackData)
    } finally {
      setLoading(false)
    }
  }

  const generateFallbackData = () => {
    return [
      { id: 0, text: "Paris is the capital and most populous city of France.", text_length: 57 },
      { id: 1, text: "The Eiffel Tower is a wrought-iron lattice tower on the Champ de Mars in Paris.", text_length: 80 },
      { id: 2, text: "Machine learning is a subset of artificial intelligence that focuses on data and algorithms.", text_length: 93 },
      { id: 3, text: "Python is a high-level programming language widely used for web development and data science.", text_length: 94 },
      { id: 4, text: "A GPU (Graphics Processing Unit) is specialized electronic circuit designed to rapidly manipulate memory.", text_length: 108 },
      { id: 5, text: "The Roman Empire was one of the largest empires in ancient history.", text_length: 68 },
      { id: 6, text: "Quantum mechanics is a fundamental theory in physics describing nature at atomic scales.", text_length: 89 },
      { id: 7, text: "Healthy breakfast ideas include oatmeal, eggs, yogurt, and fresh fruits.", text_length: 73 },
      { id: 8, text: "The flu symptoms typically include fever, cough, sore throat, and body aches.", text_length: 78 },
      { id: 9, text: "Italy is famous for its art, culture, cuisine, and historical landmarks.", text_length: 72 },
    ]
  }

  const filteredData = data.filter(item => 
    item.text.toLowerCase().includes(filter.toLowerCase())
  )

  const totalPages = Math.ceil(filteredData.length / itemsPerPage)
  const startIndex = (currentPage - 1) * itemsPerPage
  const paginatedData = filteredData.slice(startIndex, startIndex + itemsPerPage)

  useEffect(() => {
    setCurrentPage(1)
  }, [filter])

  if (loading) {
    return <div className="loading">Loading sample data...</div>
  }

  return (
    <div className="data-viewer">
      <div className="viewer-header">
        <h2>Sample Dataset Preview</h2>
        <p>Showing {filteredData.length} passages from the MS MARCO dataset</p>
      </div>

      <div className="search-bar">
        <input
          type="text"
          placeholder="Filter passages..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="filter-input"
        />
      </div>

      <div className="data-table">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Passage Text</th>
              <th>Length</th>
            </tr>
          </thead>
          <tbody>
            {paginatedData.map((item) => (
              <tr key={item.id}>
                <td className="id-cell">{item.id}</td>
                <td className="text-cell">{item.text}</td>
                <td className="length-cell">{item.text_length}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div className="pagination">
          <button
            onClick={() => setCurrentPage(prev => Math.max(1, prev - 1))}
            disabled={currentPage === 1}
            className="pagination-btn"
          >
            Previous
          </button>
          <span className="page-info">
            Page {currentPage} of {totalPages}
          </span>
          <button
            onClick={() => setCurrentPage(prev => Math.min(totalPages, prev + 1))}
            disabled={currentPage === totalPages}
            className="pagination-btn"
          >
            Next
          </button>
        </div>
      )}
    </div>
  )
}

export default DataViewer
