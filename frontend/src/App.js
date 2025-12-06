import React, { useState } from 'react';
import './App.css';
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function App() {
  const [text, setText] = useState('');
  const [url, setUrl] = useState('');
  const [inputMode, setInputMode] = useState('text'); // 'text' or 'url'
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [options, setOptions] = useState({
    includeTasks: true,
    includeDecisions: true,
    includeDeadlines: true,
  });

  const handleSummarize = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      let payload = {
        text: inputMode === 'text' ? text : '',
        include_tasks: options.includeTasks,
        include_decisions: options.includeDecisions,
        include_deadlines: options.includeDeadlines,
      };

      if (inputMode === 'url') {
        // Try to extract from URL first
        const urlResponse = await axios.post(`${API_BASE_URL}/extract-url`, {
          url: url,
        });
        
        if (urlResponse.data.text) {
          payload.text = urlResponse.data.text;
        } else {
          // If URL extraction not available, show message
          setError('URL extraction requires API configuration. Please paste the document text directly.');
          setLoading(false);
          return;
        }
      }

      if (!payload.text || payload.text.trim().length < 50) {
        setError('Please provide text with at least 50 characters.');
        setLoading(false);
        return;
      }

      const response = await axios.post(`${API_BASE_URL}/summarize`, payload);
      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.error || 
        err.message || 
        'An error occurred while summarizing. Please try again.'
      );
      console.error('Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setText('');
    setUrl('');
    setResult(null);
    setError(null);
  };

  return (
    <div className="App">
      <div className="container">
        <header className="header">
          <h1>Smart Document Summarizer</h1>
          <p className="subtitle">Transform long Jira tickets and Confluence pages into concise summaries</p>
        </header>

        <div className="main-content">
          <div className="input-section">
            <div className="mode-selector">
              <button
                className={`mode-btn ${inputMode === 'text' ? 'active' : ''}`}
                onClick={() => setInputMode('text')}
              >
                Paste Text
              </button>
              <button
                className={`mode-btn ${inputMode === 'url' ? 'active' : ''}`}
                onClick={() => setInputMode('url')}
              >
                Jira/Confluence URL
              </button>
            </div>

            {inputMode === 'text' ? (
              <textarea
                className="text-input"
                placeholder="Paste your Jira ticket, Confluence page, or any long document here..."
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={12}
              />
            ) : (
              <input
                type="text"
                className="url-input"
                placeholder="Enter Jira or Confluence URL (e.g., https://yourcompany.atlassian.net/browse/PROJ-123)"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
              />
            )}

            <div className="options-section">
              <h3>Extract Additional Information:</h3>
              <div className="options-grid">
                <label className="option-label">
                  <input
                    type="checkbox"
                    checked={options.includeTasks}
                    onChange={(e) =>
                      setOptions({ ...options, includeTasks: e.target.checked })
                    }
                  />
                  <span>Key Tasks</span>
                </label>
                <label className="option-label">
                  <input
                    type="checkbox"
                    checked={options.includeDecisions}
                    onChange={(e) =>
                      setOptions({
                        ...options,
                        includeDecisions: e.target.checked,
                      })
                    }
                  />
                  <span>Decisions</span>
                </label>
                <label className="option-label">
                  <input
                    type="checkbox"
                    checked={options.includeDeadlines}
                    onChange={(e) =>
                      setOptions({
                        ...options,
                        includeDeadlines: e.target.checked,
                      })
                    }
                  />
                  <span>Deadlines</span>
                </label>
              </div>
            </div>

            <div className="button-group">
              <button
                className="btn btn-primary"
                onClick={handleSummarize}
                disabled={loading || (inputMode === 'text' && !text.trim()) || (inputMode === 'url' && !url.trim())}
              >
                {loading ? 'Summarizing...' : 'Generate Summary'}
              </button>
              <button className="btn btn-secondary" onClick={handleClear}>
                Clear
              </button>
            </div>
          </div>

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {result && (
            <div className="result-section">
              <h2>Summary</h2>
              <div className="summary-box">
                <p>{result.summary}</p>
              </div>

              {result.tasks && result.tasks.length > 0 && (
                <div className="info-box">
                  <h3>Key Tasks</h3>
                  <ul>
                    {result.tasks.map((task, index) => (
                      <li key={index}>{task}</li>
                    ))}
                  </ul>
                </div>
              )}

              {result.decisions && result.decisions.length > 0 && (
                <div className="info-box">
                  <h3>Decisions</h3>
                  <ul>
                    {result.decisions.map((decision, index) => (
                      <li key={index}>{decision}</li>
                    ))}
                  </ul>
                </div>
              )}

              {result.deadlines && result.deadlines.length > 0 && (
                <div className="info-box">
                  <h3>Deadlines</h3>
                  <ul>
                    {result.deadlines.map((deadline, index) => (
                      <li key={index}>{deadline}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>

        <footer className="footer">
          <p>Powered by Hugging Face Transformers (BART) | Built for Atlassian Products</p>
        </footer>
      </div>
    </div>
  );
}

export default App;

