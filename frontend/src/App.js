import React, { useState } from 'react';
import './App.css';
import FileUpload from './components/FileUpload';
import SummaryDisplay from './components/SummaryDisplay';
import MethodSelector from './components/MethodSelector';

function App() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [method, setMethod] = useState('tfidf_position');
  const [topPercent, setTopPercent] = useState(30);

  const handleSummarize = async (file) => {
    setLoading(true);
    setError(null);
    setSummary(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('method', method);
      formData.append('top_percent', topPercent / 100);

      // Try proxy first, fallback to direct URL
      let apiUrl = '/api/summarize';
      let response;
      
      try {
        response = await fetch(apiUrl, {
          method: 'POST',
          body: formData,
        });
      } catch (proxyError) {
        // If proxy fails, try direct connection
        apiUrl = 'http://localhost:8000/api/summarize';
        response = await fetch(apiUrl, {
          method: 'POST',
          body: formData,
        });
      }

      if (!response.ok) {
        let errorData;
        try {
          errorData = await response.json();
        } catch {
          errorData = { detail: `Server error: ${response.status} ${response.statusText}` };
        }
        throw new Error(errorData.detail || 'Failed to summarize paper');
      }

      const data = await response.json();
      setSummary(data);
    } catch (err) {
      setError(err.message || 'Failed to connect to server. Make sure the backend is running on http://localhost:8000');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>📄 Research Paper Summarization</h1>
          <p>Upload a research paper (PDF or TXT) and get an AI-powered summary using TF-IDF</p>
        </header>

        <div className="main-content">
          <div className="upload-section">
            <MethodSelector
              method={method}
              setMethod={setMethod}
              topPercent={topPercent}
              setTopPercent={setTopPercent}
            />
            <FileUpload onUpload={handleSummarize} loading={loading} />
          </div>

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {loading && (
            <div className="loading">
              <div className="spinner"></div>
              <p>Processing your paper... This may take a moment.</p>
            </div>
          )}

          {summary && <SummaryDisplay summary={summary} />}
        </div>

        <footer className="footer">
          <p>Powered by TF-IDF Extractive Summarization</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
