import React, { useState, useEffect } from 'react';
import './SummaryDisplay.css';

function SummaryDisplay({ results }) {
  console.log('[SummaryDisplay] Component rendered');
  console.log('[SummaryDisplay] Results data:', {
    filename: results?.filename,
    num_sentences: results?.num_sentences,
    original_length: results?.original_length,
    approachesCount: results?.approaches ? Object.keys(results.approaches).length : 0
  });

  const [copiedIndex, setCopiedIndex] = useState(null);

  useEffect(() => {
    if (results) {
      console.log('[SummaryDisplay] ========================================');
      console.log('[SummaryDisplay] Displaying results for:', results.filename);
      console.log('[SummaryDisplay] Original document:', {
        sentences: results.num_sentences,
        characters: results.original_length
      });
      
      if (results.approaches) {
        Object.keys(results.approaches).forEach(approachKey => {
          const approach = results.approaches[approachKey];
          console.log(`[SummaryDisplay] Approach "${approachKey}":`, {
            summaryLength: approach.summary?.length || 0,
            summarySentences: approach.num_summary_sentences,
            hasEvaluation: !!approach.evaluation,
            evaluationMetrics: approach.evaluation ? {
              rouge1: (approach.evaluation.rouge1 * 100).toFixed(2) + '%',
              rouge2: (approach.evaluation.rouge2 * 100).toFixed(2) + '%',
              rougeL: (approach.evaluation.rougeL * 100).toFixed(2) + '%'
            } : null,
            hasError: !!approach.error
          });
        });
      }
      console.log('[SummaryDisplay] ========================================');
    }
  }, [results]);

  const handleCopy = (text, index) => {
    console.log('[SummaryDisplay] Copy button clicked for approach index:', index);
    console.log('[SummaryDisplay] Summary length to copy:', text.length, 'characters');
    navigator.clipboard.writeText(text).then(() => {
      console.log('[SummaryDisplay] ✓ Summary copied to clipboard successfully');
      setCopiedIndex(index);
      setTimeout(() => {
        console.log('[SummaryDisplay] Copy confirmation timeout - resetting copied state');
        setCopiedIndex(null);
      }, 2000);
    }).catch(err => {
      console.error('[SummaryDisplay] ✗ Failed to copy to clipboard:', err);
    });
  };

  const formatEvaluation = (evaluation) => {
    if (!evaluation) {
      console.log('[SummaryDisplay] No evaluation data available - reference summary not provided');
      return (
        <div className="evaluation-na">
          <p>No reference summary provided for evaluation</p>
        </div>
      );
    }

    console.log('[SummaryDisplay] Formatting evaluation metrics:', {
      rouge1: (evaluation.rouge1 * 100).toFixed(2) + '%',
      rouge2: (evaluation.rouge2 * 100).toFixed(2) + '%',
      rougeL: (evaluation.rougeL * 100).toFixed(2) + '%'
    });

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

  const approaches = [
    { key: 'tfidf_statistical', title: 'TF-IDF + Statistical Features', icon: '📊' },
    { key: 'textrank', title: 'TextRank (Graph-Based)', icon: '🕸️' },
    { key: 'bert', title: 'BERT-based Extractive', icon: '🤖' }
  ];

  return (
    <div className="summary-display-all">
      <div className="summary-header-all">
        <h2>📋 Summaries from All Approaches</h2>
        {results.filename && (
          <div className="file-info">
            <strong>File:</strong> {results.filename}
          </div>
        )}
        {results.num_sentences && (
          <div className="file-info">
            <strong>Original:</strong> {results.num_sentences} sentences | 
            <strong> Length:</strong> {results.original_length?.toLocaleString()} characters
          </div>
        )}
      </div>

      <div className="approaches-container">
        {approaches.map((approach, index) => {
          const approachData = results.approaches?.[approach.key];
          
          console.log(`[SummaryDisplay] Rendering approach "${approach.key}" (index ${index})`);
          
          if (!approachData) {
            console.log(`[SummaryDisplay] ⚠ No data for approach "${approach.key}" - skipping`);
            return null;
          }

          if (approachData.error) {
            console.error(`[SummaryDisplay] ✗ Error in approach "${approach.key}":`, approachData.error);
            return (
              <div key={approach.key} className="approach-card error-card">
                <div className="approach-header">
                  <h3>{approach.icon} {approach.title}</h3>
                </div>
                <div className="error-message">
                  <strong>Error:</strong> {approachData.error}
                </div>
              </div>
            );
          }

          console.log(`[SummaryDisplay] ✓ Rendering successful summary for "${approach.key}"`);

          return (
            <div key={approach.key} className="approach-card">
              <div className="approach-header">
                <h3>{approach.icon} {approach.title}</h3>
                <button
                  className="copy-btn"
                  onClick={() => handleCopy(approachData.summary, index)}
                  title="Copy summary to clipboard"
                >
                  {copiedIndex === index ? '✓ Copied!' : '📋 Copy'}
                </button>
              </div>

              {formatEvaluation(approachData.evaluation)}

              <div className="summary-content">
                <div className="summary-text">
                  {approachData.summary.split('\n').map((paragraph, pIndex) => (
                    paragraph.trim() && (
                      <p key={pIndex}>{paragraph.trim()}</p>
                    )
                  ))}
                </div>
              </div>

              <div className="summary-stats">
                <div className="stat">
                  <span className="stat-label">Summary Sentences:</span>
                  <span className="stat-value">{approachData.num_summary_sentences || 'N/A'}</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Summary Length:</span>
                  <span className="stat-value">
                    {approachData.summary.length.toLocaleString()} characters
                  </span>
                </div>
                {results.original_length && (
                  <div className="stat">
                    <span className="stat-label">Compression Ratio:</span>
                    <span className="stat-value">
                      {((1 - approachData.summary.length / results.original_length) * 100).toFixed(1)}%
                    </span>
                  </div>
                )}
              </div>
            </div>
          );
        })}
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
