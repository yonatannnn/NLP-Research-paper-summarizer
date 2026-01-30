import React, { useState, useEffect } from 'react';
import './MethodSelector.css';

function MethodSelector({ method, setMethod, topPercent, setTopPercent }) {
  const [methods, setMethods] = useState([]);
  const [expanded, setExpanded] = useState(false);

  useEffect(() => {
    const fetchMethods = async () => {
      try {
        let response = await fetch('/api/methods');
        if (!response.ok) {
          // Fallback to direct URL
          response = await fetch('http://localhost:8000/api/methods');
        }
        const data = await response.json();
        setMethods(data.methods);
      } catch (err) {
        console.error('Failed to fetch methods:', err);
        // Set default methods if fetch fails
        setMethods([
          { id: 'first_n', name: 'First-N Baseline', description: 'Selects first 5 sentences' },
          { id: 'random', name: 'Random Baseline', description: 'Randomly selects 5 sentences' },
          { id: 'tfidf_only', name: 'TF-IDF Only', description: 'Scores by sum of TF-IDF values' },
          { id: 'tfidf_position', name: 'TF-IDF + Position', description: 'Adds bias for intro/conclusion sentences' },
          { id: 'tfidf_length', name: 'TF-IDF + Length Normalization', description: 'Normalizes scores by sentence length' }
        ]);
      }
    };
    fetchMethods();
  }, []);

  const getMethodName = (methodId) => {
    const methodObj = methods.find(m => m.id === methodId);
    return methodObj ? methodObj.name : methodId;
  };

  return (
    <div className="method-selector">
      <div className="selector-row">
        <div className="selector-group">
          <label htmlFor="method-select">Summarization Method:</label>
          <select
            id="method-select"
            value={method}
            onChange={(e) => setMethod(e.target.value)}
            className="method-select"
          >
            {methods.map(m => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
          <button
            className="info-btn"
            onClick={() => setExpanded(!expanded)}
            title="Show method descriptions"
          >
            ℹ️
          </button>
        </div>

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
            onChange={(e) => setTopPercent(parseInt(e.target.value))}
            className="percent-slider"
          />
          <div className="slider-labels">
            <span>10%</span>
            <span>50%</span>
          </div>
        </div>
      </div>

      {expanded && (
        <div className="method-descriptions">
          <h4>Method Descriptions:</h4>
          <ul>
            {methods.map(m => (
              <li key={m.id}>
                <strong>{m.name}:</strong> {m.description}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default MethodSelector;
