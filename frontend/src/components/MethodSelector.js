import React, { useState } from 'react';
import './MethodSelector.css';

function MethodSelector({ topPercent, setTopPercent, referenceFile, setReferenceFile }) {
  console.log('[MethodSelector] Component rendered with:', {
    topPercent,
    hasReferenceFile: !!referenceFile
  });

  const handleReferenceFileChange = (e) => {
    console.log('[MethodSelector] ========================================');
    console.log('[MethodSelector] Reference file input changed');
    const file = e.target.files[0];
    if (file) {
      console.log('[MethodSelector] Reference file selected:', {
        name: file.name,
        size: file.size,
        type: file.type,
        sizeKB: (file.size / 1024).toFixed(2)
      });
      setReferenceFile(file);
      console.log('[MethodSelector] ✓ Reference file set in state');
    } else {
      console.log('[MethodSelector] Reference file cleared');
      setReferenceFile(null);
    }
    console.log('[MethodSelector] ========================================');
  };

  const handleTopPercentChange = (e) => {
    const newValue = parseInt(e.target.value);
    console.log('[MethodSelector] Summary length slider changed:', newValue, '%');
    setTopPercent(newValue);
  };

  return (
    <div className="method-selector">
      <div className="selector-row">
        <div className="selector-group">
          <label htmlFor="percent-slider">
            Summary Length: {topPercent}%
          </label>
          <input
            id="percent-slider"
            type="range"
            min="10"
            max="50"
            value={topPercent}
            onChange={handleTopPercentChange}
            className="percent-slider"
          />
          <div className="slider-labels">
            <span>10%</span>
            <span>50%</span>
          </div>
        </div>

        <div className="selector-group">
          <label htmlFor="reference-file">
            Reference Summary (Optional - for evaluation):
          </label>
          <input
            id="reference-file"
            type="file"
            accept=".pdf,.txt"
            onChange={handleReferenceFileChange}
            className="file-input"
          />
          {referenceFile && (
            <span className="file-name">Selected: {referenceFile.name}</span>
          )}
        </div>
      </div>

      <div className="info-box">
        <p><strong>Three Approaches Will Be Compared:</strong></p>
        <ul>
          <li><strong>TF-IDF + Statistical:</strong> Keyword frequency with position and length features</li>
          <li><strong>TextRank:</strong> Graph-based centrality using sentence similarity</li>
          <li><strong>BERT-based:</strong> Deep contextual understanding using transformer models</li>
        </ul>
        {referenceFile && (
          <p className="evaluation-note">
            ✓ Evaluation metrics (ROUGE-1, ROUGE-2, ROUGE-L) will be calculated using your reference summary.
          </p>
        )}
      </div>
    </div>
  );
}

export default MethodSelector;
