// Drive Optimizer Pro - Optimization Progress Component
import React, { useState, useEffect } from 'react';
import './Dashboard.css';

export default function OptimizationProgress({ status = {} }) {
  const [progressLog, setProgressLog] = useState([]);

  // Sample progress data if not provided
  const displayStatus = {
    progress: status.progress || 45,
    currentFile: status.currentFile || 'documents/resume.pdf',
    currentSize: status.currentSize || 2.4,
    speed: status.speed || 145,
    eta: status.eta || 23,
    filesProcessed: status.filesProcessed || 127,
    totalFiles: status.totalFiles || 280,
    ...status
  };

  useEffect(() => {
    // Generate sample log entries
    const sampleLog = [
      { file: 'project-backup.tar', size: 3.8, status: 'completed', time: '2026-05-05 14:32:15' },
      { file: 'old-project.zip', size: 2.1, status: 'completed', time: '2026-05-05 14:31:42' },
      { file: 'cache_temp.tmp', size: 1.2, status: 'completed', time: '2026-05-05 14:30:18' },
      { file: 'video-export.mp4', size: 4.5, status: 'completed', time: '2026-05-05 14:28:55' },
      { file: 'large-archive.zip', size: 5.2, status: 'completed', time: '2026-05-05 14:27:22' },
      { file: 'temp-files.zip', size: 0.8, status: 'completed', time: '2026-05-05 14:26:45' },
      { file: 'old-media.zip', size: 1.5, status: 'completed', time: '2026-05-05 14:25:30' },
      { file: 'backup-2024.zip', size: 2.3, status: 'completed', time: '2026-05-05 14:24:12' },
      { file: 'logs-archive.tar', size: 0.9, status: 'completed', time: '2026-05-05 14:23:00' },
      { file: 'dev-files.zip', size: 1.7, status: 'completed', time: '2026-05-05 14:21:45' }
    ];
    setProgressLog(sampleLog);
  }, []);

  return (
    <div className="optimization-progress-container">
      <div className="progress-header">
        <h3>Optimization in Progress</h3>
        <p className="progress-subtitle">
          Processing {displayStatus.filesProcessed} of {displayStatus.totalFiles} files
        </p>
      </div>

      <div className="progress-metrics">
        <div className="metric-card">
          <div className="metric-label">Overall Progress</div>
          <div className="metric-value">{displayStatus.progress}%</div>
          <div className="progress-bar-container">
            <div className="progress-bar">
              <div
                className="progress-fill"
                style={{ width: `${displayStatus.progress}%` }}
              ></div>
            </div>
          </div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Speed</div>
          <div className="metric-value">{displayStatus.speed} MB/s</div>
          <div className="metric-description">Current transfer rate</div>
        </div>

        <div className="metric-card">
          <div className="metric-label">Time Remaining</div>
          <div className="metric-value">{displayStatus.eta} min</div>
          <div className="metric-description">Estimated</div>
        </div>
      </div>

      <div className="current-operation">
        <h4>Current Operation</h4>
        <div className="current-file-info">
          <div className="file-icon">📄</div>
          <div className="file-details">
            <div className="file-name">Moving: {displayStatus.currentFile}</div>
            <div className="file-size">{displayStatus.currentSize} MB</div>
          </div>
          <div className="operation-status">
            <span className="status-indicator processing"></span>
            <span>In Progress</span>
          </div>
        </div>
      </div>

      <div className="operation-log">
        <h4>Recent Operations (Last 10)</h4>
        <div className="log-list">
          {progressLog.slice(0, 10).map((entry, index) => (
            <div key={index} className="log-entry">
              <div className="log-timestamp">{entry.time}</div>
              <div className="log-file">
                <span className="log-icon">✓</span>
                {entry.file}
              </div>
              <div className="log-size">{entry.size} GB</div>
              <div className="log-status">
                <span className="status-badge completed">{entry.status}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="progress-info">
        <div className="info-box">
          <span className="info-icon">ℹ️</span>
          <span>Do not close this window or turn off your computer during optimization.</span>
        </div>
      </div>
    </div>
  );
}
