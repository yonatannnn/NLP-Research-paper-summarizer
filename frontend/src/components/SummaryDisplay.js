import React, { useState } from 'react';
import './SummaryDisplay.css';

function SummaryDisplay({ summary }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(summary.summary);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const getMethodName = (methodId) => {
    const names = {
      'first_n': 'First-N Baseline',
      'random': 'Random Baseline',
      'tfidf_only': 'TF-IDF Only',
      'tfidf_position': 'TF-IDF + Position',
      'tfidf_length': 'TF-IDF + Length Normalization'
    };
    return names[methodId] || methodId;
  };

  return (
    <div className="summary-display">
      <div className="summary-header">
        <div className="summary-info">
          <h2>📋 Summary</h2>
          <div className="summary-meta">
            <span className="meta-item">
              <strong>Method:</strong> {getMethodName(summary.method)}
            </span>
            {summary.num_sentences && (
              <span className="meta-item">
                <strong>Original:</strong> {summary.num_sentences} sentences
              </span>
            )}
            {summary.num_summary_sentences && (
              <span className="meta-item">
                <strong>Summary:</strong> ~{summary.num_summary_sentences} sentences
              </span>
            )}
            {summary.filename && (
              <span className="meta-item">
                <strong>File:</strong> {summary.filename}
              </span>
            )}
          </div>
        </div>
        <button
          className="copy-btn"
          onClick={handleCopy}
          title="Copy summary to clipboard"
        >
          {copied ? '✓ Copied!' : '📋 Copy'}
        </button>
      </div>

      <div className="summary-content">
        <div className="summary-text">
          {summary.summary.split('\n').map((paragraph, index) => (
            paragraph.trim() && (
              <p key={index}>{paragraph.trim()}</p>
            )
          ))}
        </div>
      </div>

      {summary.original_length && (
        <div className="summary-stats">
          <div className="stat">
            <span className="stat-label">Original Length:</span>
            <span className="stat-value">{summary.original_length.toLocaleString()} characters</span>
          </div>
          <div className="stat">
            <span className="stat-label">Summary Length:</span>
            <span className="stat-value">{summary.summary.length.toLocaleString()} characters</span>
          </div>
          <div className="stat">
            <span className="stat-label">Compression Ratio:</span>
            <span className="stat-value">
              {((1 - summary.summary.length / summary.original_length) * 100).toFixed(1)}%
            </span>
          </div>
        </div>
      )}
    </div>
  );
}

export default SummaryDisplay;
