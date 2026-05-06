// Drive Optimizer Pro - Results Summary Component
import React from 'react';
import './Dashboard.css';

export default function ResultsSummary({ results = {} }) {
  // Sample results data if not provided
  const displayResults = {
    beforeAfter: [
      { drive: 'C:', before: 465.2, after: 320.4, freed: 144.8 },
      { drive: 'D:', before: 512.0, after: 467.3, freed: 44.7 },
      { drive: 'H:', before: 200.0, after: 645.6, freed: -445.6 }
    ],
    spaceSummary: {
      duplicates: 150,
      tempFiles: 45,
      archives: 205
    },
    filesRecovered: 2847,
    backupPath: 'H:\\System_Optimization_Backup_2026-05-05',
    ...results
  };

  const getTotalFreed = () => {
    return displayResults.beforeAfter.reduce((sum, item) => {
      return sum + (item.freed > 0 ? item.freed : 0);
    }, 0);
  };

  const getTotalMovedTo = () => {
    return displayResults.beforeAfter.reduce((sum, item) => {
      return sum + (item.freed < 0 ? Math.abs(item.freed) : 0);
    }, 0);
  };

  return (
    <div className="results-summary-container">
      <div className="results-header">
        <h3>Optimization Complete!</h3>
        <p className="results-subtitle">Your drives have been successfully optimized</p>
      </div>

      <div className="results-highlights">
        <div className="highlight-card">
          <div className="highlight-value">{getTotalFreed().toFixed(1)}GB</div>
          <div className="highlight-label">Space Freed</div>
          <div className="highlight-icon">📈</div>
        </div>
        <div className="highlight-card">
          <div className="highlight-value">{displayResults.filesRecovered}</div>
          <div className="highlight-label">Files Recovered</div>
          <div className="highlight-icon">📁</div>
        </div>
        <div className="highlight-card">
          <div className="highlight-value">{getTotalMovedTo().toFixed(1)}GB</div>
          <div className="highlight-label">Moved to Storage</div>
          <div className="highlight-icon">💾</div>
        </div>
      </div>

      <div className="before-after-section">
        <h4>Storage Comparison</h4>
        <div className="comparison-table">
          <div className="table-header">
            <div className="col-drive">Drive</div>
            <div className="col-before">Before</div>
            <div className="col-after">After</div>
            <div className="col-freed">Change</div>
            <div className="col-bar">Visualization</div>
          </div>
          {displayResults.beforeAfter.map((item, index) => {
            const percentChange = ((item.freed) / item.before) * 100;
            const isFreed = item.freed > 0;
            return (
              <div key={index} className="table-row">
                <div className="col-drive">{item.drive}</div>
                <div className="col-before">{item.before.toFixed(1)}GB</div>
                <div className="col-after">{item.after.toFixed(1)}GB</div>
                <div className={`col-freed ${isFreed ? 'freed' : 'added'}`}>
                  {isFreed ? '-' : '+'}{Math.abs(item.freed).toFixed(1)}GB
                </div>
                <div className="col-bar">
                  <div className="comparison-bar">
                    <div className="before-segment" style={{
                      width: `${(item.before / (item.before + 100)) * 100}%`
                    }}></div>
                    <div className="after-segment" style={{
                      width: `${(item.after / (item.before + 100)) * 100}%`
                    }}></div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <div className="space-breakdown">
        <h4>Space Freed Breakdown</h4>
        <div className="breakdown-cards">
          <div className="breakdown-card">
            <div className="breakdown-icon">📋</div>
            <div className="breakdown-content">
              <div className="breakdown-value">{displayResults.spaceSummary.duplicates}GB</div>
              <div className="breakdown-label">Duplicates Removed</div>
            </div>
          </div>
          <div className="breakdown-card">
            <div className="breakdown-icon">🗑️</div>
            <div className="breakdown-content">
              <div className="breakdown-value">{displayResults.spaceSummary.tempFiles}GB</div>
              <div className="breakdown-label">Temporary Files Cleaned</div>
            </div>
          </div>
          <div className="breakdown-card">
            <div className="breakdown-icon">📦</div>
            <div className="breakdown-content">
              <div className="breakdown-value">{displayResults.spaceSummary.archives}GB</div>
              <div className="breakdown-label">Archived to External</div>
            </div>
          </div>
        </div>
      </div>

      <div className="recovery-section">
        <h4>Recovery & Restoration</h4>
        <div className="recovery-info">
          <div className="info-item">
            <span className="info-label">Backup Location:</span>
            <span className="info-value">{displayResults.backupPath}</span>
          </div>
          <div className="recovery-note">
            <span className="note-icon">💡</span>
            <span className="note-text">
              A complete backup of all moved files has been created. If you need to restore any files,
              you can access them from the backup location above.
            </span>
          </div>
        </div>
        <button className="btn btn-secondary recovery-btn">
          Restore from Backup
        </button>
      </div>

      <div className="optimization-tips">
        <h4>Optimization Tips</h4>
        <ul className="tips-list">
          <li>
            <span className="tip-number">1</span>
            <span className="tip-text">Regularly run Drive Optimizer to maintain peak performance</span>
          </li>
          <li>
            <span className="tip-number">2</span>
            <span className="tip-text">Monitor backup storage to ensure adequate capacity</span>
          </li>
          <li>
            <span className="tip-number">3</span>
            <span className="tip-text">Enable automatic scheduling for weekly optimization</span>
          </li>
          <li>
            <span className="tip-number">4</span>
            <span className="tip-text">Archive old projects to external drives periodically</span>
          </li>
        </ul>
      </div>
    </div>
  );
}
