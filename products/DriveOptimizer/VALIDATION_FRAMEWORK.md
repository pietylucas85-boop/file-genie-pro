# Drive Optimizer - Validation Framework

## Overview

The Validation Framework ensures optimization plans are safe before execution. It implements multi-layered protection to prevent data loss and system corruption.

## Architecture

### Components

1. **Protected Paths Configuration** (`config/protected-paths.json`)
   - System-critical paths (Windows, Program Files, etc.)
   - User critical paths (AppData, Documents, Desktop, etc.)
   - Files that should never be modified

2. **Validation Engine** (`engines/validator.py`)
   - Comprehensive plan validation
   - System file protection checks
   - Backup space verification
   - File access and permission validation
   - Safety scoring (0.0 to 1.0)

3. **Pre-Flight Checklist** (`engines/pre-flight.py`)
   - Disk space availability
   - Backup path accessibility
   - Target drive connectivity
   - Running process detection
   - Operation duration estimation
   - System resource checks
   - Antivirus interference detection

4. **Validation Service** (`backend/validation-service.js`)
   - Node.js wrapper for Python engines
   - Quick validation for rapid feedback
   - Integration with Express.js API

5. **API Endpoints** (main.js)
   - `POST /api/validate-plan` - Validate optimization plan
   - `POST /api/preflight-check` - Run pre-flight checks
   - `GET /api/validation-status/:sessionId` - Get validation results

## Validation Checks

### System File Protection ✓
- Blocks deletion of Windows system files
- Prevents moves to protected directories
- Detects critical system paths
- Severity: CRITICAL

### Backup Space Verification ✓
- Checks available space on backup drive
- Requires >26GB for full system backup
- Adds 2GB safety margin
- Severity: CRITICAL

### File Access Validation ✓
- Detects locked or inaccessible files
- Checks file permissions
- Identifies potential access issues
- Severity: WARNING

### Destination Validation ✓
- Verifies all target drives are online
- Checks destination writeability
- Ensures adequate free space
- Severity: CRITICAL

### Operation Duration ✓
- Estimates completion time
- Assumes 100 MB/s average speed
- Warns if operation > 8 hours
- Severity: WARNING

## Safety Scoring

Safety score is calculated from 0.0 to 1.0:

```
Base Score: 1.0

Deductions:
- System file violation: -0.2
- Insufficient backup space: -0.2
- Destination inaccessible: -0.2
- Locked files detected: -0.1
- Permission issues: -0.1
- Long operation (>8h): -0.05

Minimum Score: 0.0
```

### Approval Thresholds

- **Safety Score ≥ 0.9**: APPROVED (proceed with confidence)
- **Safety Score 0.8-0.9**: NEEDS_REVIEW (check warnings)
- **Safety Score < 0.8**: REJECTED (do not proceed)

## Validation Report

Each validation returns a comprehensive report:

```json
{
  "status": "APPROVED|NEEDS_REVIEW|REJECTED",
  "safety_score": 0.95,
  "reasons": ["critical issues if any"],
  "warnings": ["non-blocking warnings"],
  "checks_passed": 5,
  "checks_total": 6,
  "recommendations": ["suggested actions"],
  "blocked_moves": [
    {
      "path": "C:\\Windows\\file.sys",
      "operation": "delete|move",
      "reason": "Protected system path",
      "severity": "critical"
    }
  ],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Pre-Flight Checklist

Before execution, the system verifies:

- [ ] Sufficient disk space (need 5GB+ minimum free)
- [ ] Backup path is accessible and writable
- [ ] All target drives are online
- [ ] No blocking processes (Explorer, sync services, etc.)
- [ ] Operation duration is reasonable (<8 hours)
- [ ] System memory adequate (>1GB free)
- [ ] Antivirus not interfering

## Protected Paths

### System Critical
```
C:\Windows
C:\Program Files
C:\Program Files (x86)
C:\ProgramData
C:\$RECYCLE.BIN
C:\System Volume Information
C:\boot
C:\Recovery
```

### User Critical
```
C:\Users\[username]\AppData
C:\Users\[username]\Documents
C:\Users\[username]\Desktop
C:\Users\[username]\Downloads
C:\Users\[username]\Pictures
C:\Users\[username]\Music
C:\Users\[username]\Videos
```

## Usage Examples

### JavaScript (Node.js)

```javascript
const ValidationService = require('./validation-service');
const service = new ValidationService();

// Quick validation
const plan = {
  moves: [...],
  deletions: [...],
  backup_drive: 'H:',
  total_size_bytes: 1024 * 1024 * 1024
};

const report = service.validatePlanQuick(plan);
console.log(`Status: ${report.status}`);
console.log(`Safety Score: ${report.safety_score}`);
console.log(`Can Proceed: ${report.safety_score >= 0.8}`);
```

### API Endpoints

```bash
# Validate a plan
curl -X POST http://localhost:3001/api/validate-plan \
  -H "Content-Type: application/json" \
  -d '{
    "plan": {
      "moves": [...],
      "deletions": [...],
      "backup_drive": "H:",
      "total_size_bytes": 1073741824
    }
  }'

# Run pre-flight checks
curl -X POST http://localhost:3001/api/preflight-check \
  -H "Content-Type: application/json" \
  -d '{"plan": {...}}'

# Get validation status
curl http://localhost:3001/api/validation-status/session-id-123
```

## Testing

Run the test suite:

```bash
cd products/DriveOptimizer/src/backend/engines
python test_validator.py
```

Test scenarios covered:
- Safe plans (should be APPROVED)
- Plans with system file violations (should be REJECTED)
- Plans with protected destination paths (should be REJECTED)
- Large operations (should warn about duration)
- Permission issues (should warn or reject)

## Integration

### Pre-Execution Flow

1. User creates optimization plan
2. **POST /api/validate-plan** - Validate for system safety
3. **POST /api/preflight-check** - Check system readiness
4. **GET /api/validation-status** - Review results
5. If `status == 'APPROVED'` and `safety_score >= 0.8`:
   - User can proceed with execution
6. If issues found:
   - Display blocked moves and recommendations
   - User must modify plan

### Execution Flow

1. Plan must pass validation (status == 'APPROVED')
2. Safety score must be >= 0.8
3. Pre-flight checks must all pass
4. User explicitly confirms execution
5. System creates backup before any changes
6. Operations proceed with monitoring

## Safety Features

### Data Protection
- ✓ Critical file/path detection
- ✓ Backup space verification
- ✓ Backup creation before changes
- ✓ Operation verification logging
- ✓ Recovery information generation

### System Protection
- ✓ System file preservation
- ✓ Protected path enforcement
- ✓ Permission validation
- ✓ Access control checking
- ✓ File lock detection

### User Protection
- ✓ Operation duration estimation
- ✓ Risk assessment scoring
- ✓ Detailed issue reporting
- ✓ Actionable recommendations
- ✓ Clear go/no-go decision

## Configuration

Edit `config/protected-paths.json` to customize:

```json
{
  "protected": ["C:\\Windows", ...],
  "critical": ["C:\\Users\\*\\AppData", ...],
  "systemCritical": ["pagefile.sys", ...],
  "backupExempt": ["*.tmp", "Thumbs.db", ...]
}
```

## Performance

- Quick validation: <100ms
- Full validation: <5 seconds
- Pre-flight checks: <3 seconds
- Minimal system impact

## Future Enhancements

- [ ] Machine learning-based risk scoring
- [ ] Historical analysis of successful operations
- [ ] Custom protection rules per user
- [ ] Real-time process monitoring during execution
- [ ] Rollback capability for failed operations
- [ ] Multi-drive transaction support
- [ ] Network path protection
- [ ] Cloud storage integration

## Support

For validation framework issues or questions:
- Check `PRODUCT_SUMMARY.md` for architecture overview
- Review test examples in `test_validator.py`
- Check API responses for detailed error messages
- Review logs at `appdata/DriveOptimizer/combined.log`
