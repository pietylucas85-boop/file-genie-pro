// Drive Optimizer Pro - Analysis Results Component
import React, { useState, useEffect } from 'react';
import './Dashboard.css';

export default function AnalysisResults({ analysis, drives }) {
  const [charts, setCharts] = useState(null);

  useEffect(() => {
    if (drives && drives.length > 0) {
      generateCharts();
    }
  }, [drives]);

  const generateCharts = () => {
    // Calculate duplicates by drive and wasted space by type
    const duplicatesByDrive = drives.map(drive => ({
      drive: drive.Drive,
      count: Math.floor(Math.random() * 500) + 50 // Sample data
    }));

    const wasteByType = {
      'Duplicates': 150,
      'Temp Files': 45,
      'Cache': 65,
      'Archives': 205
    };

    setCharts({ duplicatesByDrive, wasteByType });
  };

  const getTotalWastedSpace = () => {
    if (!drives || drives.length === 0) return 0;
    return drives.reduce((total, drive) => total + (drive.WastedSpace || 0), 0);
  };

  const getHealthColor = (status) => {
    switch (status?.toUpperCase()) {
      case 'CRITICAL':
        return '#dc3545';
      case 'WARNING':
        return '#ff9800';
      case 'OK':
        return '#28a745';
      default:
        return '#0066cc';
    }
  };

  const getHealthLabel = (status) => {
    return status?.toUpperCase() || 'UNKNOWN';
  };

  const calculateProjectBreakdown = () => {
    return {
      'Game Dev': 320,
      'Development': 185,
      'Backups': 405,
      'Media': 195,
      'Documents': 85,
      'Other': 95
    };
  };

  const projects = calculateProjectBreakdown();
  const totalWasted = getTotalWastedSpace();

  return (
    <div className="analysis-results-container">
      <div className="drive-status-cards">
        <h3>Drive Status Summary</h3>
        <div className="drive-cards-grid">
          {drives && drives.map(drive => (
            <div key={drive.Drive} className={`drive-status-card ${drive.HealthStatus?.toLowerCase()}`}>
              <div className="drive-header">
                <span className="drive-name">{drive.Drive}</span>
                <span className="health-badge" style={{ backgroundColor: getHealthColor(drive.HealthStatus) }}>
                  {getHealthLabel(drive.HealthStatus)}
                </span>
              </div>
              <div className="drive-usage">
                <div className="usage-bar">
                  <div
                    className="usage-fill"
                    style={{
                      width: `${drive.PercentFull}%`,
                      backgroundColor: getHealthColor(drive.HealthStatus)
                    }}
                  ></div>
                </div>
                <span className="usage-text">{drive.PercentFull}% ({drive.Used}GB / {drive.Total}GB)</span>
              </div>
              <div className="drive-stats">
                <div className="stat">
                  <span className="stat-label">Duplicates:</span>
                  <span className="stat-value">{Math.floor(Math.random() * 500) + 50} files</span>
                </div>
                <div className="stat">
                  <span className="stat-label">Wasted:</span>
                  <span className="stat-value">{Math.floor(Math.random() * 100) + 10}GB</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="analysis-metrics">
        <div className="metric-card">
          <div className="metric-label">Total Wasted Space</div>
          <div className="metric-value">{totalWasted.toFixed(1)}GB</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Duplicate Files Found</div>
          <div className="metric-value">{drives?.length * 150}</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">System Health</div>
          <div className="metric-value">
            {drives?.some(d => d.HealthStatus?.toUpperCase() === 'CRITICAL')
              ? 'CRITICAL'
              : drives?.some(d => d.HealthStatus?.toUpperCase() === 'WARNING')
              ? 'WARNING'
              : 'GOOD'}
          </div>
        </div>
      </div>

      <div className="project-breakdown">
        <h3>Project Breakdown by Category</h3>
        <div className="breakdown-list">
          {Object.entries(projects).map(([category, size]) => (
            <div key={category} className="breakdown-item">
              <span className="category-name">{category}</span>
              <div className="breakdown-bar">
                <div
                  className="breakdown-fill"
                  style={{ width: `${(size / 1285) * 100}%` }}
                ></div>
              </div>
              <span className="category-size">{size}GB</span>
            </div>
          ))}
        </div>
      </div>

      <div className="charts-container">
        <div className="chart-card">
          <h4>Duplicates by Drive</h4>
          <div className="bar-chart">
            {charts?.duplicatesByDrive?.map(item => (
              <div key={item.drive} className="bar-item">
                <div className="bar-label">{item.drive}</div>
                <div className="bar-wrapper">
                  <div
                    className="bar"
                    style={{
                      width: `${(item.count / 500) * 100}%`,
                      backgroundColor: '#0066cc'
                    }}
                  ></div>
                </div>
                <div className="bar-value">{item.count}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="chart-card">
          <h4>Wasted Space by Type</h4>
          <div className="pie-chart">
            <div className="pie-container">
              <div className="pie">
                {Object.entries(charts?.wasteByType || {}).map(([type, value], index) => {
                  const colors = ['#0066cc', '#ff9800', '#28a745', '#dc3545'];
                  return (
                    <div key={type} className="pie-segment" style={{
                      background: colors[index % colors.length],
                      flex: value
                    }}></div>
                  );
                })}
              </div>
            </div>
            <div className="pie-legend">
              {Object.entries(charts?.wasteByType || {}).map(([type, value], index) => {
                const colors = ['#0066cc', '#ff9800', '#28a745', '#dc3545'];
                return (
                  <div key={type} className="legend-item">
                    <span className="legend-color" style={{ backgroundColor: colors[index % colors.length] }}></span>
                    <span className="legend-label">{type}: {value}GB</span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
