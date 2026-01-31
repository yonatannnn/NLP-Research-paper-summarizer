import React, { useState, useEffect } from 'react';
import './SummaryDisplay.css';

function SummaryDisplay({ results }) {
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [activeTab, setActiveTab] = useState(0);

  const approaches = [
    { key: 'tfidf_statistical', title: 'TF-IDF + Statistical', icon: '📊' },
    { key: 'textrank', title: 'TextRank (Graph-Based)', icon: '🕸️' },
    { key: 'bert', title: 'BERT Extractive', icon: '🤖' }
  ];

  // Reset to first tab when new results arrive
  useEffect(() => {
    setActiveTab(0);
  }, [results]);

  const handleCopy = (text, index) => {
    navigator.clipboard.writeText(text).then(() => {
      setCopiedIndex(index);
      setTimeout(() => setCopiedIndex(null), 2000);
    }).catch(err => {
      console.error('[SummaryDisplay] Failed to copy:', err);
    });
  };

  const formatEvaluation = (evaluation) => {
    if (!evaluation) {
      return (
        <div className="evaluation-na">
          <p>No reference summary provided for evaluation</p>
        </div>
      );
    }

    return (
      <div className="evaluation-metrics">
        <h4>ROUGE Evaluation Metrics:</h4>
        <div className="metrics-grid">
          <div className="metric-item">
            <span className="metric-label">ROUGE-1:</span>
            <span className="metric-value">{(evaluation.rouge1 * 100).toFixed(2)}%</span>
          </div>
          <div className="metric-item">
            <span className="metric-label">ROUGE-2:</span>
            <span className="metric-value">{(evaluation.rouge2 * 100).toFixed(2)}%</span>
          </div>
          <div className="metric-item">
            <span className="metric-label">ROUGE-L:</span>
            <span className="metric-value">{(evaluation.rougeL * 100).toFixed(2)}%</span>
          </div>
        </div>
      </div>
    );
  };

  const activeApproach = approaches[activeTab];
  const approachData = results.approaches?.[activeApproach.key];

  return (
    <div className="summary-display-all">
      <div className="summary-header-all">
        <h2>Summaries from All Approaches</h2>
        <div className="file-info-row">
          {results.filename && (
            <span className="file-info-item">
              <strong>File:</strong> {results.filename}
            </span>
          )}
          {results.num_sentences && (
            <span className="file-info-item">
              <strong>Sentences:</strong> {results.num_sentences}
            </span>
          )}
          {results.original_length && (
            <span className="file-info-item">
              <strong>Length:</strong> {results.original_length?.toLocaleString()} chars
            </span>
          )}
        </div>
      </div>

      {/* Tab bar */}
      <div className="tab-bar">
        {approaches.map((approach, index) => {
          const data = results.approaches?.[approach.key];
          const hasError = data?.error;
          return (
            <button
              key={approach.key}
              className={`tab-btn ${activeTab === index ? 'tab-active' : ''} ${hasError ? 'tab-error' : ''}`}
              onClick={() => setActiveTab(index)}
            >
              <span className="tab-icon">{approach.icon}</span>
              <span className="tab-title">{approach.title}</span>
            </button>
          );
        })}
      </div>

      {/* Active tab content */}
      <div className="tab-content">
        {!approachData ? (
          <div className="no-results">
            <p>No data available for this approach.</p>
          </div>
        ) : approachData.error ? (
          <div className="error-message">
            <strong>Error:</strong> {approachData.error}
          </div>
        ) : (
          <>
            <div className="tab-content-header">
              <h3>{activeApproach.icon} {activeApproach.title}</h3>
              <button
                className="copy-btn"
                onClick={() => handleCopy(approachData.summary, activeTab)}
                title="Copy summary to clipboard"
              >
                {copiedIndex === activeTab ? '✓ Copied!' : 'Copy'}
              </button>
            </div>

            {formatEvaluation(approachData.evaluation)}

            <div className="summary-stats">
              <div className="stat">
                <span className="stat-label">Summary Sentences</span>
                <span className="stat-value">{approachData.num_summary_sentences || 'N/A'}</span>
              </div>
              <div className="stat">
                <span className="stat-label">Summary Length</span>
                <span className="stat-value">
                  {approachData.summary.length.toLocaleString()} chars
                </span>
              </div>
              {results.original_length && (
                <div className="stat">
                  <span className="stat-label">Compression</span>
                  <span className="stat-value">
                    {((1 - approachData.summary.length / results.original_length) * 100).toFixed(1)}%
                  </span>
                </div>
              )}
            </div>

            <div className="summary-content">
              <div className="summary-text">
                {approachData.sentences && approachData.sentences.length > 0 ? (
                  <ol className="summary-sentences">
                    {approachData.sentences.map((sentence, sIndex) => (
                      <li key={sIndex} className="summary-sentence">{sentence}</li>
                    ))}
                  </ol>
                ) : (
                  approachData.summary.split('\n').map((paragraph, pIndex) => (
                    paragraph.trim() && (
                      <p key={pIndex}>{paragraph.trim()}</p>
                    )
                  ))
                )}
              </div>
            </div>
          </>
        )}
      </div>

      {results.approaches && Object.keys(results.approaches).length === 0 && (
        <div className="no-results">
          <p>No summaries were generated. Please check the error messages above.</p>
        </div>
      )}
    </div>
  );
}

export default SummaryDisplay;
