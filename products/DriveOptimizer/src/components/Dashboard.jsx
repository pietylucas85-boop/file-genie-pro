// Drive Optimizer Pro - Main Dashboard Component
import React, { useState, useEffect } from 'react';
import './Dashboard.css';
import AnalysisResults from './AnalysisResults';
import PlanReview from './PlanReview';
import OptimizationProgress from './OptimizationProgress';
import ResultsSummary from './ResultsSummary';

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('analyze');
  const [drives, setDrives] = useState([]);
  const [analysis, setAnalysis] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [optimization, setOptimization] = useState(null);
  const [plan, setPlan] = useState(null);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const API_BASE = 'http://localhost:3001/api';

  // Analyze drives
  const handleAnalyze = async () => {
    setIsAnalyzing(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/analyze-duplicates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
      });
      const data = await response.json();
      setAnalysis(data);
      setActiveTab('results');

      // Poll for results
      const sessionId = data.sessionId;
      const pollInterval = setInterval(async () => {
        try {
          const statusResponse = await fetch(`${API_BASE}/status/${sessionId}`);
          const statusData = await statusResponse.json();

          if (statusData.status === 'completed') {
            clearInterval(pollInterval);
            setIsAnalyzing(false);
            setDrives(statusData.results?.Drives || []);
            setActiveTab('review');
          }
        } catch (pollError) {
          console.error('Poll error:', pollError);
        }
      }, 1000);
    } catch (error) {
      console.error('Analysis error:', error);
      setError('Failed to analyze drives. Please try again.');
      setIsAnalyzing(false);
    }
  };

  // Generate optimization plan
  const handleGeneratePlan = async () => {
    if (!analysis?.sessionId) {
      setError('Please analyze your drives first');
      return;
    }
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/generate-plan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sessionId: analysis.sessionId
        })
      });
      const planData = await response.json();
      setPlan(planData);
      setActiveTab('review');
    } catch (error) {
      console.error('Plan generation error:', error);
      setError('Failed to generate optimization plan. Please try again.');
    }
  };

  // Approve and execute plan
  const handleApprovePlan = async (approvedPlan) => {
    if (!analysis?.sessionId) {
      setError('Session lost. Please analyze drives again.');
      return;
    }
    setError(null);
    setIsOptimizing(true);
    setActiveTab('execute');
    try {
      const response = await fetch(`${API_BASE}/execute-plan`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sessionId: analysis.sessionId,
          options: { safety: 'high', backup: true }
        })
      });

      const executeData = await response.json();
      setOptimization({ sessionId: analysis.sessionId, progress: 0 });

      // Poll for progress updates
      const pollInterval = setInterval(async () => {
        try {
          const statusResponse = await fetch(`${API_BASE}/status/${analysis.sessionId}`);
          const statusData = await statusResponse.json();

          if (statusData.status === 'completed') {
            clearInterval(pollInterval);
            setIsOptimizing(false);
            setResults(statusData.results || {});
            setActiveTab('results');
          } else {
            setOptimization({
              sessionId: analysis.sessionId,
              progress: statusData.progress || 0,
              currentFile: statusData.currentFile,
              speed: statusData.speed,
              eta: statusData.eta
            });
          }
        } catch (pollError) {
          console.error('Status poll error:', pollError);
        }
      }, 500);
    } catch (error) {
      console.error('Execution error:', error);
      setError('Failed to execute optimization plan. Please try again.');
      setIsOptimizing(false);
    }
  };

  // Reject plan and go back to analyze
  const handleRejectPlan = () => {
    setPlan(null);
    setAnalysis(null);
    setDrives([]);
    setActiveTab('analyze');
  };


  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Drive Optimizer Pro</h1>
        <p className="subtitle">Optimize Your Storage, Boost Your Performance</p>
      </header>

      {/* Error Alert */}
      {error && (
        <div className="error-alert">
          <span className="error-icon">⚠️</span>
          <span className="error-message">{error}</span>
          <button
            className="error-close"
            onClick={() => setError(null)}
          >
            ✕
          </button>
        </div>
      )}

      <div className="dashboard-content">
        {/* Tab Navigation */}
        <div className="tab-navigation">
          <button
            className={`tab-button ${activeTab === 'analyze' ? 'active' : ''}`}
            onClick={() => setActiveTab('analyze')}
          >
            <span className="tab-icon">🔍</span>
            <span className="tab-text">Analyze</span>
          </button>
          <button
            className={`tab-button ${activeTab === 'review' ? 'active' : ''}`}
            onClick={() => setActiveTab('review')}
            disabled={!analysis}
          >
            <span className="tab-icon">📋</span>
            <span className="tab-text">Review Plan</span>
          </button>
          <button
            className={`tab-button ${activeTab === 'execute' ? 'active' : ''}`}
            onClick={() => setActiveTab('execute')}
            disabled={!plan}
          >
            <span className="tab-icon">⚡</span>
            <span className="tab-text">Execute</span>
          </button>
          <button
            className={`tab-button ${activeTab === 'results' ? 'active' : ''}`}
            onClick={() => setActiveTab('results')}
            disabled={!results}
          >
            <span className="tab-icon">✓</span>
            <span className="tab-text">Results</span>
          </button>
        </div>

        {/* Analyze Tab */}
        {activeTab === 'analyze' && (
          <section className="tab-content analyze-tab">
            <h2>Analyze Your Drives</h2>
            <p className="tab-description">
              Scan your system to detect duplicate files, wasted space, and optimization opportunities.
            </p>
            <button
              className="btn btn-primary btn-large"
              onClick={handleAnalyze}
              disabled={isAnalyzing}
            >
              {isAnalyzing ? 'Analyzing Drives...' : 'Start Analysis'}
            </button>
            {isAnalyzing && (
              <div className="analyzing-indicator">
                <div className="spinner"></div>
                <p>Scanning your drives... This may take a few moments.</p>
              </div>
            )}
          </section>
        )}

        {/* Review Tab */}
        {activeTab === 'review' && (
          <section className="tab-content review-tab">
            {!plan ? (
              <div>
                <h2>Generate Optimization Plan</h2>
                <p className="tab-description">
                  {analysis ? 'Analysis complete. Click below to generate your personalized optimization plan.' : 'Please complete the analysis first.'}
                </p>
                {analysis && (
                  <div>
                    <AnalysisResults analysis={analysis} drives={drives} />
                    <button
                      className="btn btn-primary btn-large"
                      onClick={handleGeneratePlan}
                    >
                      Generate Optimization Plan
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <PlanReview
                plan={plan}
                onApprove={handleApprovePlan}
                onReject={handleRejectPlan}
              />
            )}
          </section>
        )}

        {/* Execute Tab */}
        {activeTab === 'execute' && (
          <section className="tab-content execute-tab">
            <OptimizationProgress status={optimization} />
          </section>
        )}

        {/* Results Tab */}
        {activeTab === 'results' && (
          <section className="tab-content results-tab">
            <ResultsSummary results={results} />
          </section>
        )}

        {/* Features Section (Always Visible) */}
        <section className="features-section">
          <h2>Key Features</h2>
          <div className="features-grid">
            <div className="feature">
              <div className="feature-icon">🔍</div>
              <h3>Deep Analysis</h3>
              <p>Detect duplicate files and unused applications</p>
            </div>
            <div className="feature">
              <div className="feature-icon">⚡</div>
              <h3>Smart Optimization</h3>
              <p>Organize files by performance tier</p>
            </div>
            <div className="feature">
              <div className="feature-icon">🛡️</div>
              <h3>Safety First</h3>
              <p>Full backup before any changes</p>
            </div>
            <div className="feature">
              <div className="feature-icon">📊</div>
              <h3>Reports</h3>
              <p>Detailed analysis and savings reports</p>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
