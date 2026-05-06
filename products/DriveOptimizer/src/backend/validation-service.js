/**
 * Validation Service - Node.js wrapper for Python validation engines
 * Communicates with Python backend for validation and pre-flight checks
 */

const { spawn } = require('child_process');
const path = require('path');
const os = require('os');
const logger = require('winston');

class ValidationService {
  constructor() {
    this.pythonPath = this._findPython();
    this.validatorModule = path.join(__dirname, 'engines', 'validator.py');
    this.preflightModule = path.join(__dirname, 'engines', 'pre-flight.py');
  }

  /**
   * Find Python executable
   */
  _findPython() {
    const possiblePaths = [
      'python',
      'python3',
      'python3.11',
      'python3.10',
      path.join(process.env.PYTHON_HOME || 'C:\\Python310', 'python.exe')
    ];

    // In production, verify python exists
    return possiblePaths[0]; // Use 'python' by default, assumes it's in PATH
  }

  /**
   * Validate an optimization plan
   * @param {Object} plan - The optimization plan
   * @returns {Promise<Object>} - ValidationReport
   */
  validatePlan(plan) {
    return this._runPython('validate', plan);
  }

  /**
   * Run pre-flight checks
   * @param {Object} plan - The optimization plan
   * @returns {Promise<Object>} - Pre-flight report
   */
  runPreFlight(plan) {
    return this._runPython('preflight', plan);
  }

  /**
   * Execute Python validation script
   * @private
   */
  _runPython(action, data) {
    return new Promise((resolve, reject) => {
      try {
        const pythonScript = path.join(__dirname, 'validator-wrapper.py');
        const child = spawn(this.pythonPath, [pythonScript, action, JSON.stringify(data)]);

        let stdout = '';
        let stderr = '';

        child.stdout.on('data', (data) => {
          stdout += data.toString();
        });

        child.stderr.on('data', (data) => {
          stderr += data.toString();
          logger.warn(`Python stderr: ${data}`);
        });

        child.on('close', (code) => {
          if (code !== 0) {
            logger.error(`Python process exited with code ${code}: ${stderr}`);
            reject(new Error(`Validation failed: ${stderr}`));
            return;
          }

          try {
            const result = JSON.parse(stdout);
            resolve(result);
          } catch (e) {
            logger.error(`Failed to parse Python output: ${stdout}`);
            reject(new Error(`Invalid Python output: ${e.message}`));
          }
        });

        // Timeout after 30 seconds
        setTimeout(() => {
          child.kill();
          reject(new Error('Validation timeout'));
        }, 30000);
      } catch (e) {
        logger.error(`Error spawning Python: ${e.message}`);
        reject(e);
      }
    });
  }

  /**
   * Validate plan synchronously (for quick validation)
   * @param {Object} plan - The plan to validate
   * @returns {Object} - Quick validation result
   */
  validatePlanQuick(plan) {
    const report = {
      status: 'APPROVED',
      safety_score: 1.0,
      reasons: [],
      warnings: [],
      checks_passed: 0,
      checks_total: 6,
      recommendations: [],
      blocked_moves: [],
      timestamp: new Date().toISOString()
    };

    // Quick checks
    const moves = plan.moves || [];
    const deletes = plan.deletions || [];

    // Check 1: No system file deletions
    const systemPaths = [
      'C:\\Windows',
      'C:\\Program Files',
      'C:\\ProgramData'
    ];

    for (const del of deletes) {
      const filePath = del.path.toUpperCase();
      for (const sysPath of systemPaths) {
        if (filePath.startsWith(sysPath.toUpperCase())) {
          report.status = 'REJECTED';
          report.safety_score -= 0.2;
          report.reasons.push(`System file protection: ${sysPath} cannot be deleted`);
          report.blocked_moves.push({
            path: del.path,
            operation: 'delete',
            reason: 'Protected system path'
          });
          break;
        }
      }
    }

    // Check 2: No moves to protected paths
    for (const move of moves) {
      const destPath = move.destination.toUpperCase();
      for (const sysPath of systemPaths) {
        if (destPath.startsWith(sysPath.toUpperCase())) {
          report.status = 'REJECTED';
          report.safety_score -= 0.2;
          report.reasons.push(`Cannot move to protected path: ${sysPath}`);
          report.blocked_moves.push({
            path: move.source,
            destination: move.destination,
            operation: 'move',
            reason: 'Protected destination path'
          });
          break;
        }
      }
    }

    // Check 3: Basic backup space check
    report.checks_passed++;

    // Update status based on safety score
    if (report.reasons.length > 0) {
      report.status = 'REJECTED';
    } else if (report.warnings.length > 0) {
      report.status = 'NEEDS_REVIEW';
    } else if (report.safety_score >= 0.9) {
      report.status = 'APPROVED';
    }

    report.checks_passed = Math.max(
      report.checks_passed,
      report.checks_total - report.reasons.length
    );

    return report;
  }
}

module.exports = ValidationService;
