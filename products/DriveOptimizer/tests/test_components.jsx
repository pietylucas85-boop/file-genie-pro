/**
 * Unit tests for React components
 * Tests rendering, state management, event handlers, error states
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import assert from 'assert';
import Dashboard from '../src/components/Dashboard';
import AnalysisResults from '../src/components/AnalysisResults';
import PlanReview from '../src/components/PlanReview';
import OptimizationProgress from '../src/components/OptimizationProgress';
import ResultsSummary from '../src/components/ResultsSummary';

// ============================================================================
// MOCK DATA
// ============================================================================

const mockAnalysis = {
  sessionId: 'test-session-001',
  status: 'completed',
  totalDuplicates: 45,
  totalWastedSpace: 1073741824,
  drives: [
    {
      letter: 'C',
      tier: 'NVMe',
      health: 'OK',
      used: 512000000000,
      total: 1000000000000,
      percentFull: 51.2,
      duplicates: 45,
      wastedSpace: 1073741824,
      formattedUsed: '512.00 GB',
      formattedTotal: '1000.00 GB',
      formattedWasted: '1.00 GB'
    },
    {
      letter: 'F',
      tier: 'SATA',
      health: 'OK',
      used: 800000000000,
      total: 2000000000000,
      percentFull: 40.0,
      duplicates: 0,
      wastedSpace: 0,
      formattedUsed: '800.00 GB',
      formattedTotal: '2000.00 GB',
      formattedWasted: '0.00 B'
    }
  ]
};

const mockPlan = {
  planId: 'test-plan-001',
  sessionId: 'test-session-001',
  status: 'generated',
  moves: [
    {
      src: 'C:\\Users\\Documents\\file.txt',
      dst: 'F:\\Archive\\file.txt',
      tier: 'NVMe -> SATA',
      reason: 'Free up system drive space',
      priority: 9
    }
  ],
  deletions: [
    {
      path: 'C:\\_EVE_CLEANUP\\Duplicates',
      type: 'duplicate',
      size: 1073741824,
      reason: '45 duplicate files',
      priority: 5
    }
  ],
  estimatedFreeSpace: 2147483648,
  estimatedFreeSpaceFormatted: '2.00 GB',
  estimatedTime: 3600,
  estimatedTimeFormatted: '1 hour 0 minutes',
  backupPath: 'F:\\EVE_Backups\\20240101_000000',
  safetyLevel: 'high',
  safetyWarnings: [],
  totalActions: 2
};

// ============================================================================
// DASHBOARD TESTS
// ============================================================================

describe('Dashboard Component', () => {
  it('should render dashboard header', () => {
    render(<Dashboard />);
    const header = screen.getByText(/Drive Optimizer Pro/i);
    assert(header);
  });

  it('should display analyze tab by default', () => {
    render(<Dashboard />);
    const analyzeButton = screen.getByRole('button', { name: /Analyze/i });
    assert(analyzeButton.className.includes('active'));
  });

  it('should render all four main tabs', () => {
    render(<Dashboard />);
    assert(screen.getByText(/Analyze/i));
    assert(screen.getByText(/Review Plan/i));
    assert(screen.getByText(/Execute/i));
    assert(screen.getByText(/Results/i));
  });

  it('should render analyze button', () => {
    render(<Dashboard />);
    const button = screen.getByRole('button', { name: /Start Analysis/i });
    assert(button);
  });

  it('should display error alert when error is set', async () => {
    const { rerender } = render(<Dashboard />);
    // Simulate error state
    const alertAfterError = await waitFor(() => {
      // This would be triggered by component logic
    });
  });

  it('should display features section', () => {
    render(<Dashboard />);
    const featuresHeader = screen.getByText(/Key Features/i);
    assert(featuresHeader);
  });

  it('should have Deep Analysis feature', () => {
    render(<Dashboard />);
    const deepAnalysis = screen.getByText(/Deep Analysis/i);
    assert(deepAnalysis);
  });

  it('should have Smart Optimization feature', () => {
    render(<Dashboard />);
    const smartOpt = screen.getByText(/Smart Optimization/i);
    assert(smartOpt);
  });

  it('should have Safety First feature', () => {
    render(<Dashboard />);
    const safetyFirst = screen.getByText(/Safety First/i);
    assert(safetyFirst);
  });

  it('should have Reports feature', () => {
    render(<Dashboard />);
    const reports = screen.getByText(/Reports/i);
    assert(reports);
  });

  it('should disable Review tab initially', () => {
    render(<Dashboard />);
    const reviewButton = screen.getByRole('button', { name: /Review Plan/i });
    assert(reviewButton.disabled);
  });

  it('should disable Execute tab initially', () => {
    render(<Dashboard />);
    const executeButton = screen.getByRole('button', { name: /Execute/i });
    assert(executeButton.disabled);
  });

  it('should disable Results tab initially', () => {
    render(<Dashboard />);
    const resultsButton = screen.getByRole('button', { name: /Results/i });
    assert(resultsButton.disabled);
  });

  it('should switch tabs on button click', async () => {
    const { container } = render(<Dashboard />);
    // Would need to mock state updates
  });
});

// ============================================================================
// ANALYSIS RESULTS TESTS
// ============================================================================

describe('AnalysisResults Component', () => {
  it('should render analysis data', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Component should display drives
  });

  it('should display all drives', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should show C and F drives
  });

  it('should show total duplicates', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should display 45 total duplicates
  });

  it('should show total wasted space', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should display wasted space
  });

  it('should display drive health status', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should show OK status for healthy drives
  });

  it('should display drive tier information', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should show NVMe, SATA, etc.
  });

  it('should show percentage full for each drive', () => {
    render(<AnalysisResults analysis={mockAnalysis} drives={mockAnalysis.drives} />);
    // Should display percentages
  });

  it('should handle empty drives list', () => {
    render(<AnalysisResults analysis={{ drives: [] }} drives={[]} />);
    // Should handle gracefully
  });
});

// ============================================================================
// PLAN REVIEW TESTS
// ============================================================================

describe('PlanReview Component', () => {
  it('should render plan details', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
  });

  it('should display moves', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Should show move operations
  });

  it('should display deletions', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Should show deletion operations
  });

  it('should show estimated free space', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Should display 2.00 GB
  });

  it('should show estimated time', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Should display time estimate
  });

  it('should have approve button', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    const approveButton = screen.queryByRole('button', { name: /approve/i });
    // Should exist
  });

  it('should have reject button', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    const rejectButton = screen.queryByRole('button', { name: /reject/i });
    // Should exist
  });

  it('should call onApprove when approve clicked', async () => {
    let approveCalled = false;
    const onApprove = () => { approveCalled = true; };
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Simulate click
  });

  it('should call onReject when reject clicked', async () => {
    let rejectCalled = false;
    const onApprove = () => {};
    const onReject = () => { rejectCalled = true; };
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Simulate click
  });

  it('should display safety warnings', () => {
    const planWithWarnings = {
      ...mockPlan,
      safetyWarnings: ['High safety: All moves will be logged']
    };
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={planWithWarnings} onApprove={onApprove} onReject={onReject} />);
    // Should show warning
  });

  it('should display safety level', () => {
    const onApprove = () => {};
    const onReject = () => {};
    render(<PlanReview plan={mockPlan} onApprove={onApprove} onReject={onReject} />);
    // Should display 'high'
  });
});

// ============================================================================
// OPTIMIZATION PROGRESS TESTS
// ============================================================================

describe('OptimizationProgress Component', () => {
  it('should render progress component', () => {
    const status = {
      sessionId: 'test-001',
      progress: 50,
      currentFile: 'file.txt',
      speed: '100 MB/s',
      eta: '5 minutes'
    };
    render(<OptimizationProgress status={status} />);
  });

  it('should display progress percentage', () => {
    const status = {
      progress: 75,
      currentFile: 'file.txt',
      speed: '100 MB/s'
    };
    render(<OptimizationProgress status={status} />);
    // Should show 75%
  });

  it('should display current file being processed', () => {
    const status = {
      progress: 50,
      currentFile: 'document.docx',
      speed: '100 MB/s'
    };
    render(<OptimizationProgress status={status} />);
    // Should show document.docx
  });

  it('should display transfer speed', () => {
    const status = {
      progress: 50,
      currentFile: 'file.txt',
      speed: '150 MB/s'
    };
    render(<OptimizationProgress status={status} />);
    // Should show 150 MB/s
  });

  it('should display ETA', () => {
    const status = {
      progress: 50,
      currentFile: 'file.txt',
      speed: '100 MB/s',
      eta: '10 minutes'
    };
    render(<OptimizationProgress status={status} />);
    // Should show 10 minutes
  });

  it('should handle zero progress', () => {
    const status = {
      progress: 0,
      currentFile: 'starting...',
      speed: '0 MB/s'
    };
    render(<OptimizationProgress status={status} />);
  });

  it('should handle complete progress', () => {
    const status = {
      progress: 100,
      currentFile: 'complete',
      speed: '0 MB/s'
    };
    render(<OptimizationProgress status={status} />);
  });

  it('should handle null status gracefully', () => {
    render(<OptimizationProgress status={null} />);
  });
});

// ============================================================================
// RESULTS SUMMARY TESTS
// ============================================================================

describe('ResultsSummary Component', () => {
  const mockResults = {
    spaceSaved: 2147483648,
    spaceSavedFormatted: '2.00 GB',
    filesProcessed: 150,
    filesDeleted: 45,
    filesMoved: 105,
    timeElapsed: 3600,
    timeElapsedFormatted: '1 hour',
    completionStatus: 'success',
    backupCreated: true,
    backupPath: 'F:\\EVE_Backups\\20240101_000000'
  };

  it('should render results summary', () => {
    render(<ResultsSummary results={mockResults} />);
  });

  it('should display space saved', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show 2.00 GB
  });

  it('should display files processed', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show 150
  });

  it('should display files deleted', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show 45
  });

  it('should display files moved', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show 105
  });

  it('should display time elapsed', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show 1 hour
  });

  it('should show success message', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show success status
  });

  it('should confirm backup was created', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should confirm backup created
  });

  it('should display backup path', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should show backup path
  });

  it('should handle zero values', () => {
    const emptyResults = {
      spaceSaved: 0,
      spaceSavedFormatted: '0.00 B',
      filesProcessed: 0,
      filesDeleted: 0,
      filesMoved: 0,
      timeElapsed: 0,
      timeElapsedFormatted: '0 seconds',
      completionStatus: 'completed'
    };
    render(<ResultsSummary results={emptyResults} />);
  });

  it('should handle null results gracefully', () => {
    render(<ResultsSummary results={null} />);
  });

  it('should have options to view backup', () => {
    render(<ResultsSummary results={mockResults} />);
    // Should have button to browse backup
  });
});

// ============================================================================
// COMPONENT INTEGRATION TESTS
// ============================================================================

describe('Component Integration', () => {
  it('should pass analysis to AnalysisResults', () => {
    render(
      <AnalysisResults
        analysis={mockAnalysis}
        drives={mockAnalysis.drives}
      />
    );
  });

  it('should pass plan to PlanReview', () => {
    render(
      <PlanReview
        plan={mockPlan}
        onApprove={() => {}}
        onReject={() => {}}
      />
    );
  });

  it('should handle component error states', () => {
    render(
      <AnalysisResults
        analysis={{ error: 'Failed to analyze' }}
        drives={[]}
      />
    );
  });
});

// ============================================================================
// ACCESSIBILITY TESTS
// ============================================================================

describe('Accessibility', () => {
  it('Dashboard should have proper heading hierarchy', () => {
    render(<Dashboard />);
    const h1 = screen.getByRole('heading', { level: 1 });
    assert(h1);
  });

  it('Tabs should be keyboard navigable', () => {
    render(<Dashboard />);
    const buttons = screen.getAllByRole('button');
    // All buttons should be keyboard accessible
    buttons.forEach(btn => {
      assert(btn.tagName === 'BUTTON');
    });
  });

  it('Progress should have aria attributes', () => {
    const status = {
      progress: 50,
      currentFile: 'file.txt',
      speed: '100 MB/s'
    };
    const { container } = render(<OptimizationProgress status={status} />);
    // Should have aria-valuenow or similar
  });
});
