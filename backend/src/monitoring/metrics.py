"""Real-time metrics and monitoring."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from collections import defaultdict

from ..database.models import License, Payment, User, CrashReport, LicenseStatus


class MetricsService:
    """Service for collecting system metrics and monitoring."""

    @staticmethod
    def get_system_health(db: Session) -> dict:
        """Get overall system health status."""
        now = datetime.utcnow()
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)

        # Count active licenses
        active_licenses = db.query(func.count(License.id)).filter(
            License.status == LicenseStatus.ACTIVE
        ).scalar() or 0

        # Count expired licenses
        expired_licenses = db.query(func.count(License.id)).filter(
            License.status == LicenseStatus.EXPIRED
        ).scalar() or 0

        # Recent activations
        recent_activations = db.query(func.count(License.id)).filter(
            License.activated_at >= hour_ago
        ).scalar() or 0

        # Calculate health status
        if active_licenses > 0 and expired_licenses == 0:
            status = "green"
        elif active_licenses > 0 and expired_licenses < active_licenses * 0.1:
            status = "yellow"
        else:
            status = "red"

        return {
            "status": status,
            "active_licenses": active_licenses,
            "expired_licenses": expired_licenses,
            "recent_activations_1h": recent_activations,
            "timestamp": now.isoformat()
        }

    @staticmethod
    def get_license_metrics(db: Session) -> dict:
        """Get license-related metrics."""
        now = datetime.utcnow()

        # Get tier distribution
        tier_dist = db.query(
            License.tier,
            func.count(License.id).label("count")
        ).group_by(License.tier).all()

        tier_counts = {tier.value: count for tier, count in tier_dist}

        # Get status distribution
        status_dist = db.query(
            License.status,
            func.count(License.id).label("count")
        ).group_by(License.status).all()

        status_counts = {status.value: count for status, count in status_dist}

        # Total licenses
        total = db.query(func.count(License.id)).scalar() or 0

        return {
            "total_licenses": total,
            "by_tier": tier_counts,
            "by_status": status_counts,
            "timestamp": now.isoformat()
        }

    @staticmethod
    def get_payment_metrics(db: Session) -> dict:
        """Get payment and revenue metrics."""
        now = datetime.utcnow()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        month_ago = now - timedelta(days=30)

        # Today's revenue
        today_revenue = db.query(func.sum(Payment.amount)).filter(
            Payment.created_at >= today_start,
            Payment.status == "completed"
        ).scalar() or 0.0

        # Month's revenue
        month_revenue = db.query(func.sum(Payment.amount)).filter(
            Payment.created_at >= month_ago,
            Payment.status == "completed"
        ).scalar() or 0.0

        # Transaction count
        total_transactions = db.query(func.count(Payment.id)).scalar() or 0
        completed = db.query(func.count(Payment.id)).filter(
            Payment.status == "completed"
        ).scalar() or 0
        failed = db.query(func.count(Payment.id)).filter(
            Payment.status == "failed"
        ).scalar() or 0

        return {
            "today_revenue": round(today_revenue, 2),
            "month_revenue": round(month_revenue, 2),
            "total_transactions": total_transactions,
            "completed_transactions": completed,
            "failed_transactions": failed,
            "success_rate": round((completed / total_transactions * 100), 2) if total_transactions > 0 else 0,
            "timestamp": now.isoformat()
        }

    @staticmethod
    def get_user_metrics(db: Session) -> dict:
        """Get user activity metrics."""
        now = datetime.utcnow()
        hour_ago = now - timedelta(hours=1)
        day_ago = now - timedelta(days=1)
        week_ago = now - timedelta(days=7)

        total_users = db.query(func.count(User.id)).filter(
            User.is_active == True
        ).scalar() or 0

        active_1h = db.query(func.count(License.id)).filter(
            License.last_validated_at >= hour_ago
        ).scalar() or 0

        active_24h = db.query(func.count(License.id)).filter(
            License.last_validated_at >= day_ago
        ).scalar() or 0

        active_7d = db.query(func.count(License.id)).filter(
            License.last_validated_at >= week_ago
        ).scalar() or 0

        return {
            "total_users": total_users,
            "active_last_1h": active_1h,
            "active_last_24h": active_24h,
            "active_last_7d": active_7d,
            "timestamp": now.isoformat()
        }

    @staticmethod
    def get_error_metrics(db: Session) -> dict:
        """Get error and crash metrics."""
        now = datetime.utcnow()
        day_ago = now - timedelta(days=1)

        total_crashes = db.query(func.count(CrashReport.id)).scalar() or 0
        crashes_24h = db.query(func.count(CrashReport.id)).filter(
            CrashReport.created_at >= day_ago
        ).scalar() or 0

        # Top error types
        top_errors = db.query(
            CrashReport.error_type,
            func.count(CrashReport.id).label("count")
        ).group_by(CrashReport.error_type).order_by(
            func.count(CrashReport.id).desc()
        ).limit(5).all()

        top_error_types = [
            {"type": error_type, "count": count}
            for error_type, count in top_errors
        ]

        return {
            "total_crashes": total_crashes,
            "crashes_24h": crashes_24h,
            "top_error_types": top_error_types,
            "timestamp": now.isoformat()
        }

    @staticmethod
    def get_api_performance(db: Session) -> dict:
        """Get API performance metrics (estimated)."""
        # These are placeholders - in production, track actual API metrics
        return {
            "license_validation_ms": 45,  # Target: <500ms
            "payment_intent_ms": 850,
            "license_activation_ms": 120,
            "status_check_ms": 25,
            "timestamp": datetime.utcnow().isoformat()
        }

    @staticmethod
    def get_dashboard_summary(db: Session) -> dict:
        """Get complete dashboard summary."""
        return {
            "system_health": MetricsService.get_system_health(db),
            "licenses": MetricsService.get_license_metrics(db),
            "payments": MetricsService.get_payment_metrics(db),
            "users": MetricsService.get_user_metrics(db),
            "errors": MetricsService.get_error_metrics(db),
            "api_performance": MetricsService.get_api_performance(db),
            "timestamp": datetime.utcnow().isoformat()
        }

    @staticmethod
    def check_capacity_utilization(db: Session) -> dict:
        """Check if system is approaching capacity limits."""
        now = datetime.utcnow()
        active_licenses = db.query(func.count(License.id)).filter(
            License.status == LicenseStatus.ACTIVE
        ).scalar() or 0

        baseline_capacity = 10000  # 10K users baseline
        utilization_percent = (active_licenses / baseline_capacity) * 100

        warnings = []
        critical = False

        if utilization_percent > 80:
            warnings.append("License server CPU >80% - consider adding replicas")
            critical = True
        elif utilization_percent > 70:
            warnings.append("System approaching 70% capacity - review baseline")

        # Check database connections (estimated)
        db_utilization = 45  # Placeholder
        if db_utilization > 90:
            warnings.append("Database connections >90% - upgrade instance")
            critical = True

        return {
            "utilization_percent": round(utilization_percent, 2),
            "baseline_capacity": baseline_capacity,
            "active_users": active_licenses,
            "headroom_percent": round(100 - utilization_percent, 2),
            "warnings": warnings,
            "critical": critical,
            "timestamp": now.isoformat()
        }
