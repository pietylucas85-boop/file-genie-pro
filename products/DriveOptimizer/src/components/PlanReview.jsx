// Drive Optimizer Pro - Plan Review Component
import React, { useState } from 'react';
import './Dashboard.css';

export default function PlanReview({ plan, onApprove, onReject }) {
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [selectedMoves, setSelectedMoves] = useState([]);

  // Sample optimization plan if none provided
  const displayPlan = plan || {
    operations: [
      {
        id: 1,
        file: 'large-archive.zip',
        source: 'C:\\Users\\Documents\\large-archive.zip',
        destination: 'H:\\Archive\\large-archive.zip',
        size: 5.2,
        reason: 'Archive - Move to external HDD'
      },
      {
        id: 2,
        file: 'project-backup.tar',
        source: 'C:\\Backups\\project-backup.tar',
        destination: 'H:\\Backups\\project-backup.tar',
        size: 3.8,
        reason: 'Backup - Move to external storage'
      },
      {
        id: 3,
        file: 'cache_temp.tmp',
        source: 'C:\\Windows\\Temp\\cache_temp.tmp',
        destination: 'H:\\Cleanup\\cache_temp.tmp',
        size: 1.2,
        reason: 'Temporary - Safe to relocate'
      },
      {
        id: 4,
        file: 'old-project.zip',
        source: 'D:\\Development\\old-project.zip',
        destination: 'H:\\Archive\\old-project.zip',
        size: 2.1,
        reason: 'Inactive - Move to cold storage'
      },
      {
        id: 5,
        file: 'video-export.mp4',
        source: 'C:\\Media\\video-export.mp4',
        destination: 'H:\\Media\\video-export.mp4',
        size: 4.5,
        reason: 'Media - Move to external storage'
      }
    ],
    backupPath: 'H:\\System_Optimization_Backup_2026-05-05',
    totalFiles: 5,
    totalSpace: 16.8,
    estimatedFreeSpace: 45.6
  };

  const handleApprove = () => {
    setShowConfirmation(true);
  };

  const confirmApproval = () => {
    setShowConfirmation(false);
    if (onApprove) {
      onApprove(displayPlan);
    }
  };

  const handleReject = () => {
    if (onReject) {
      onReject();
    }
  };

  return (
    <div className="plan-review-container">
      <div className="plan-header">
        <h3>Optimization Plan Review</h3>
        <p className="plan-subtitle">Review the proposed file moves before execution</p>
      </div>

      <div className="plan-summary">
        <div className="summary-item">
          <span className="summary-label">Total Files:</span>
          <span className="summary-value">{displayPlan.totalFiles}</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Total Space:</span>
          <span className="summary-value">{displayPlan.totalSpace}GB</span>
        </div>
        <div className="summary-item">
          <span className="summary-label">Estimated Free Space After:</span>
          <span className="summary-value">{displayPlan.estimatedFreeSpace}GB</span>
        </div>
      </div>

      <div className="operations-list">
        <h4>Move Operations ({displayPlan.operations?.length || 0})</h4>
        <div className="operations-table">
          <div className="table-header">
            <div className="col-file">File</div>
            <div className="col-source">Source</div>
            <div className="col-destination">Destination</div>
            <div className="col-size">Size</div>
            <div className="col-reason">Reason</div>
          </div>
          {displayPlan.operations?.map((op, index) => (
            <div key={op.id || index} className="table-row">
              <div className="col-file">{op.file}</div>
              <div className="col-source">
                <span className="path-text">{op.source}</span>
              </div>
              <div className="col-destination">
                <span className="path-text arrow">→</span>
                <span className="path-text destination">{op.destination}</span>
              </div>
              <div className="col-size">{op.size}GB</div>
              <div className="col-reason">
                <span className="reason-badge">{op.reason}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="safety-info">
        <h4>Safety Information</h4>
        <div className="info-section">
          <div className="info-item">
            <span className="info-label">Backup Location:</span>
            <span className="info-value">{displayPlan.backupPath}</span>
          </div>
          <div className="info-item">
            <span className="info-label">Recovery:</span>
            <span className="info-value">All files backed up before any moves. Recovery available via backup path.</span>
          </div>
        </div>
        <div className="warning-box">
          <span className="warning-icon">⚠️</span>
          <span>A complete backup will be created at the location above before any operations are executed.</span>
        </div>
      </div>

      <div className="plan-actions">
        <button
          className="btn btn-success plan-approve"
          onClick={handleApprove}
        >
          Approve Plan
        </button>
        <button
          className="btn btn-danger plan-reject"
          onClick={handleReject}
        >
          Reject & Analyze Again
        </button>
      </div>

      {showConfirmation && (
        <div className="confirmation-modal-overlay">
          <div className="confirmation-modal">
            <h3>Confirm Optimization Plan</h3>
            <div className="confirmation-content">
              <p>This will move <strong>{displayPlan.totalFiles}</strong> files totaling <strong>{displayPlan.totalSpace}GB</strong>.</p>
              <p>Backup created at: <code>{displayPlan.backupPath}</code></p>
              <p>You can restore from this backup at any time if needed.</p>
            </div>
            <div className="confirmation-actions">
              <button
                className="btn btn-success"
                onClick={confirmApproval}
              >
                Yes, Proceed
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => setShowConfirmation(false)}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
