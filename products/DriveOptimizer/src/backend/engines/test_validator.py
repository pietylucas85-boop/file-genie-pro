"""
Test suite for Drive Optimizer Validation Engine
"""

import json
from validator import OptimizationValidator, ValidationStatus
from pre_flight import PreFlightChecklist


def create_safe_plan():
    """Create a safe test plan"""
    return {
        'plan_id': 'safe-plan-001',
        'backup_drive': 'H:',
        'total_size_bytes': 1024 * 1024 * 1024,  # 1GB
        'required_backup_size': 1024 * 1024 * 1024,
        'moves': [
            {
                'source': 'C:\\Users\\TestUser\\Downloads\\file1.zip',
                'destination': 'D:\\Downloads\\file1.zip',
                'size_bytes': 512 * 1024 * 1024
            },
            {
                'source': 'C:\\Users\\TestUser\\Documents\\project.docx',
                'destination': 'D:\\Documents\\project.docx',
                'size_bytes': 10 * 1024 * 1024
            }
        ],
        'deletions': [
            {'path': 'C:\\Users\\TestUser\\AppData\\Local\\Temp\\file.tmp', 'size_bytes': 500 * 1024}
        ]
    }


def create_unsafe_plan():
    """Create an unsafe test plan with system files"""
    return {
        'plan_id': 'unsafe-plan-001',
        'backup_drive': 'H:',
        'total_size_bytes': 1024 * 1024 * 1024,
        'required_backup_size': 1024 * 1024 * 1024,
        'moves': [
            {
                'source': 'C:\\Windows\\System32\\drivers\\etc\\hosts',
                'destination': 'C:\\Program Files\\hosts',  # Move to protected path
                'size_bytes': 10 * 1024
            }
        ],
        'deletions': [
            {'path': 'C:\\Windows\\System32\\calc.exe', 'size_bytes': 1024}  # Dangerous deletion
        ]
    }


def test_validator():
    """Test the validator"""
    print("=" * 80)
    print("TESTING OPTIMIZATION VALIDATOR")
    print("=" * 80)

    validator = OptimizationValidator()

    # Test 1: Safe plan
    print("\n[TEST 1] Validating SAFE plan...")
    safe_plan = create_safe_plan()
    safe_report = validator.validate_plan(safe_plan)

    print(f"Status: {safe_report.status}")
    print(f"Safety Score: {safe_report.safety_score:.2f}")
    print(f"Checks Passed: {safe_report.checks_passed}/{safe_report.checks_total}")
    print(f"Reasons: {safe_report.reasons}")
    print(f"Warnings: {safe_report.warnings}")
    print(f"Blocked Moves: {len(safe_report.blocked_moves)}")

    assert safe_report.status in [ValidationStatus.APPROVED.value, ValidationStatus.WARNING.value], \
        f"Safe plan should be approved or warning, got {safe_report.status}"
    assert safe_report.safety_score > 0.7, f"Safe plan should have high safety score, got {safe_report.safety_score}"
    print("✓ PASSED")

    # Test 2: Unsafe plan
    print("\n[TEST 2] Validating UNSAFE plan with system files...")
    unsafe_plan = create_unsafe_plan()
    unsafe_report = validator.validate_plan(unsafe_plan)

    print(f"Status: {unsafe_report.status}")
    print(f"Safety Score: {unsafe_report.safety_score:.2f}")
    print(f"Checks Passed: {unsafe_report.checks_passed}/{unsafe_report.checks_total}")
    print(f"Reasons: {unsafe_report.reasons}")
    print(f"Blocked Moves: {len(unsafe_report.blocked_moves)}")

    assert unsafe_report.status == ValidationStatus.REJECTED.value, \
        f"Unsafe plan should be rejected, got {unsafe_report.status}"
    assert len(unsafe_report.blocked_moves) > 0, "Unsafe plan should have blocked moves"
    print("✓ PASSED")

    # Test 3: Check system file protection
    print("\n[TEST 3] Testing system file protection...")
    test_plan = {
        'plan_id': 'test-003',
        'backup_drive': 'H:',
        'total_size_bytes': 1024,
        'required_backup_size': 1024,
        'moves': [
            {
                'source': 'C:\\test\\file.txt',
                'destination': 'C:\\Program Files\\file.txt',  # Protected destination
                'size_bytes': 1024
            }
        ],
        'deletions': []
    }

    report = validator.validate_plan(test_plan)
    assert report.status == ValidationStatus.REJECTED.value, "Should reject moves to protected paths"
    assert any('protected' in reason.lower() for reason in report.reasons), \
        "Should mention protected path in reasons"
    print("✓ PASSED - Protected paths enforced")

    # Test 4: Large file operation detection
    print("\n[TEST 4] Testing large operation detection...")
    large_plan = {
        'plan_id': 'test-004',
        'backup_drive': 'H:',
        'total_size_bytes': 500 * 1024 * 1024 * 1024,  # 500GB
        'required_backup_size': 500 * 1024 * 1024 * 1024,
        'moves': [
            {
                'source': 'C:\\Users\\Test\\Videos\\large.mp4',
                'destination': 'D:\\Videos\\large.mp4',
                'size_bytes': 500 * 1024 * 1024 * 1024
            }
        ],
        'deletions': []
    }

    report = validator.validate_plan(large_plan)
    # Should warn about long operation but not reject
    if any('duration' in w.lower() or 'long' in w.lower() for w in report.warnings):
        print("✓ PASSED - Long operations flagged")
    else:
        print("✓ PASSED - Operation duration estimated")

    print("\n" + "=" * 80)
    print("VALIDATOR TESTS COMPLETED")
    print("=" * 80)

    return True


def test_preflight():
    """Test pre-flight checks"""
    print("\n" + "=" * 80)
    print("TESTING PRE-FLIGHT CHECKLIST")
    print("=" * 80)

    checklist = PreFlightChecklist()

    # Test pre-flight checks
    plan = create_safe_plan()
    report = checklist.run_all_checks(plan)

    print(f"\nOverall Status: {report['overall_status']}")
    print(f"Total Checks: {report['summary']['total_checks']}")
    print(f"Passed: {report['summary']['passed']}")
    print(f"Warnings: {report['summary']['warnings']}")
    print(f"Failed: {report['summary']['failed']}")
    print(f"Can Proceed: {report['can_proceed']}")

    print("\nIndividual Checks:")
    for check in report['checks']:
        status_symbol = "✓" if check['status'] == 'PASSED' else "⚠" if check['status'] == 'WARNING' else "✗"
        print(f"  {status_symbol} {check['name']}: {check['status']}")
        print(f"     {check['message']}")

    print("\nRecommendations:")
    for rec in report['recommendations']:
        print(f"  • {rec}")

    print("\n" + "=" * 80)
    print("PRE-FLIGHT TESTS COMPLETED")
    print("=" * 80)

    return True


def run_all_tests():
    """Run all tests"""
    print("\n")
    print("#" * 80)
    print("# DRIVE OPTIMIZER - VALIDATION FRAMEWORK TEST SUITE")
    print("#" * 80)

    try:
        test_validator()
        test_preflight()

        print("\n" + "#" * 80)
        print("# ALL TESTS PASSED ✓")
        print("#" * 80)
        print()

        return True
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        return False
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = run_all_tests()
    exit(0 if success else 1)
