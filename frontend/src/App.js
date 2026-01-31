import React, { useState, useEffect } from 'react';
import './App.css';
import FileUpload from './components/FileUpload';
import SummaryDisplay from './components/SummaryDisplay';
import MethodSelector from './components/MethodSelector';

function App() {
  console.log('[App] Component initialized');
  
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [topPercent, setTopPercent] = useState(30);
  const [referenceFile, setReferenceFile] = useState(null);

  // Log state changes
  useEffect(() => {
    console.log('[App] State updated:', {
      loading,
      hasResults: !!results,
      hasError: !!error,
      topPercent,
      hasReferenceFile: !!referenceFile
    });
  }, [loading, results, error, topPercent, referenceFile]);

  const handleSummarize = async (file) => {
    console.log('[App] ========================================');
    console.log('[App] Starting summarization process...');
    console.log('[App] File details:', {
      name: file.name,
      size: file.size,
      type: file.type,
      sizeMB: (file.size / 1024 / 1024).toFixed(2)
    });
    console.log('[App] Settings:', {
      topPercent: `${topPercent}%`,
      topPercentDecimal: topPercent / 100,
      hasReferenceFile: !!referenceFile,
      referenceFileName: referenceFile?.name
    });
    
    setLoading(true);
    setError(null);
    setResults(null);
    console.log('[App] State: Loading started, cleared previous results and errors');

    try {
      console.log('[App] Step 1: Creating FormData...');
      const formData = new FormData();
      formData.append('file', file);
      formData.append('top_percent', topPercent / 100);
      console.log('[App] ✓ FormData created with file and top_percent:', topPercent / 100);
      
      // Add reference file if provided
      if (referenceFile) {
        formData.append('reference_file', referenceFile);
        console.log('[App] ✓ Reference file added to FormData:', referenceFile.name);
      } else {
        console.log('[App] ⚠ No reference file provided - evaluation will be skipped');
      }

      // Try proxy first, fallback to direct URL
      let apiUrl = '/api/summarize-all';
      let response;
      
      console.log('[App] Step 2: Attempting API call via proxy...');
      console.log('[App] API URL (proxy):', apiUrl);
      
      try {
        const startTime = Date.now();
        response = await fetch(apiUrl, {
          method: 'POST',
          body: formData,
        });
        const duration = Date.now() - startTime;
        console.log('[App] ✓ Proxy request completed in', duration, 'ms');
        console.log('[App] Response status:', response.status, response.statusText);
      } catch (proxyError) {
        console.log('[App] ⚠ Proxy request failed:', proxyError.message);
        console.log('[App] Step 2b: Falling back to direct URL...');
        // If proxy fails, try direct connection
        apiUrl = 'http://localhost:8000/api/summarize-all';
        console.log('[App] API URL (direct):', apiUrl);
        const startTime = Date.now();
        response = await fetch(apiUrl, {
          method: 'POST',
          body: formData,
        });
        const duration = Date.now() - startTime;
        console.log('[App] ✓ Direct request completed in', duration, 'ms');
        console.log('[App] Response status:', response.status, response.statusText);
      }

      console.log('[App] Step 3: Checking response...');
      if (!response.ok) {
        console.log('[App] ✗ Response not OK:', response.status, response.statusText);
        let errorData;
        try {
          errorData = await response.json();
          console.log('[App] Error data:', errorData);
        } catch {
          errorData = { detail: `Server error: ${response.status} ${response.statusText}` };
          console.log('[App] Could not parse error JSON, using default error message');
        }
        throw new Error(errorData.detail || 'Failed to summarize paper');
      }

      console.log('[App] Step 4: Parsing response JSON...');
      const data = await response.json();
      console.log('[App] ✓ Response received successfully');
      console.log('[App] Response data structure:', {
        filename: data.filename,
        num_sentences: data.num_sentences,
        original_length: data.original_length,
        approaches: Object.keys(data.approaches || {})
      });
      
      // Log details for each approach
      if (data.approaches) {
        Object.keys(data.approaches).forEach(approachKey => {
          const approach = data.approaches[approachKey];
          console.log(`[App] Approach "${approachKey}":`, {
            hasSummary: !!approach.summary,
            summaryLength: approach.summary?.length || 0,
            numSummarySentences: approach.num_summary_sentences,
            hasEvaluation: !!approach.evaluation,
            hasError: !!approach.error
          });
        });
      }
      
      setResults(data);
      console.log('[App] ✓ Results set in state');
      console.log('[App] ========================================');
    } catch (err) {
      console.error('[App] ✗ Error occurred:', err);
      console.error('[App] Error message:', err.message);
      console.error('[App] Error stack:', err.stack);
      setError(err.message || 'Failed to connect to server. Make sure the backend is running on http://localhost:8000');
      console.log('[App] ========================================');
    } finally {
      setLoading(false);
      console.log('[App] Loading state set to false');
    }
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>📄 Research Paper Summarization</h1>
          <p>Compare three advanced summarization approaches: TF-IDF + Statistical, TextRank, and BERT-based</p>
        </header>

        <div className="main-content">
          <div className="upload-section">
            <MethodSelector
              topPercent={topPercent}
              setTopPercent={(value) => {
                console.log('[App] Summary length changed:', value, '%');
                setTopPercent(value);
              }}
              referenceFile={referenceFile}
              setReferenceFile={(file) => {
                if (file) {
                  console.log('[App] Reference file selected:', file.name, `(${(file.size / 1024).toFixed(2)} KB)`);
                } else {
                  console.log('[App] Reference file cleared');
                }
                setReferenceFile(file);
              }}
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
              <p>Processing your paper with all three approaches... This may take a moment.</p>
            </div>
          )}

          {results && <SummaryDisplay results={results} />}
        </div>

        <footer className="footer">
          <p>Powered by TF-IDF, TextRank, and BERT Extractive Summarization</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
