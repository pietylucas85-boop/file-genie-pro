"""
Database models for EVE license server and user management.
"""

from datetime import datetime, timedelta
from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, Enum, Text, Index
from sqlalchemy.ext.declarative import declarative_base
import enum
import uuid

Base = declarative_base()


class LicenseTier(enum.Enum):
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class LicenseStatus(enum.Enum):
    INACTIVE = "inactive"
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"


class User(Base):
    """User account model."""
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    profile_data = Column(Text, nullable=True)  # JSON stored as text

    __table_args__ = (
        Index("idx_user_email_active", "email", "is_active"),
    )


class License(Base):
    """License key model."""
    __tablename__ = "licenses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    license_key = Column(String(64), unique=True, nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    user_email = Column(String(255), nullable=False, index=True)
    tier = Column(Enum(LicenseTier), default=LicenseTier.FREE)
    status = Column(Enum(LicenseStatus), default=LicenseStatus.INACTIVE, index=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    activated_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True, index=True)
    last_validated_at = Column(DateTime, nullable=True)

    machine_id = Column(String(255), nullable=True, index=True)
    offline_valid_until = Column(DateTime, nullable=True)  # 30-day offline window
    activation_count = Column(Integer, default=0)
    validation_count = Column(Integer, default=0)

    metadata = Column(Text, nullable=True)  # JSON for extra data

    __table_args__ = (
        Index("idx_license_key_user", "license_key", "user_id"),
        Index("idx_license_status_expiry", "status", "expires_at"),
    )


class Payment(Base):
    """Payment transaction model."""
    __tablename__ = "payments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    stripe_payment_id = Column(String(255), unique=True, nullable=False, index=True)
    user_id = Column(String(36), nullable=False, index=True)
    user_email = Column(String(255), nullable=False, index=True)
    license_id = Column(String(36), nullable=True, index=True)

    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="USD")
    status = Column(String(50), default="pending", index=True)  # pending, completed, failed, refunded
    tier = Column(Enum(LicenseTier), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime, nullable=True)

    card_last_four = Column(String(4), nullable=True)
    customer_name = Column(String(255), nullable=True)
    tax_amount = Column(Float, default=0.0)
    tax_jurisdiction = Column(String(100), nullable=True)

    error_message = Column(Text, nullable=True)
    metadata = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_payment_user_status", "user_id", "status"),
        Index("idx_payment_created", "created_at"),
    )


class CrashReport(Base):
    """Application crash report model."""
    __tablename__ = "crash_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    license_id = Column(String(36), nullable=True, index=True)
    user_id = Column(String(36), nullable=True, index=True)

    app_version = Column(String(50), nullable=False)
    os_type = Column(String(50), nullable=False)
    os_version = Column(String(100), nullable=False)

    error_type = Column(String(255), nullable=False, index=True)
    error_message = Column(Text, nullable=False)
    stack_trace = Column(Text, nullable=True)

    system_memory = Column(String(100), nullable=True)
    system_disk = Column(String(100), nullable=True)
    system_cpu = Column(String(100), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    processed = Column(Boolean, default=False, index=True)

    metadata = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_crash_license_processed", "license_id", "processed"),
        Index("idx_crash_created", "created_at"),
    )


class SystemDiagnostic(Base):
    """System diagnostics and metrics."""
    __tablename__ = "system_diagnostics"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    license_id = Column(String(36), nullable=True, index=True)
    user_id = Column(String(36), nullable=True, index=True)

    app_version = Column(String(50), nullable=False)
    os_type = Column(String(50), nullable=False)

    total_drive_space = Column(String(100), nullable=True)
    free_drive_space = Column(String(100), nullable=True)
    used_drive_space = Column(String(100), nullable=True)

    memory_total = Column(String(100), nullable=True)
    memory_available = Column(String(100), nullable=True)
    cpu_count = Column(Integer, nullable=True)

    optimization_runs = Column(Integer, default=0)
    space_freed = Column(String(100), nullable=True)

    collected_at = Column(DateTime, default=datetime.utcnow, index=True)
    user_consented = Column(Boolean, default=False)

    metadata = Column(Text, nullable=True)

    __table_args__ = (
        Index("idx_diagnostic_license", "license_id"),
        Index("idx_diagnostic_collected", "collected_at"),
    )


class LicenseBackup(Base):
    """Backup of all license keys (for recovery)."""
    __tablename__ = "license_backups"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    license_id = Column(String(36), nullable=False, index=True)
    license_key = Column(String(64), nullable=False)
    user_id = Column(String(36), nullable=False)
    user_email = Column(String(255), nullable=False)

    tier = Column(Enum(LicenseTier), nullable=False)
    status = Column(Enum(LicenseStatus), nullable=False)
    activation_date = Column(DateTime, nullable=True)
    expiry_date = Column(DateTime, nullable=True)

    backed_up_at = Column(DateTime, default=datetime.utcnow, index=True)
    backup_reason = Column(String(255), nullable=True)

    __table_args__ = (
        Index("idx_backup_license_date", "license_id", "backed_up_at"),
    )


class AuditLog(Base):
    """Audit log for compliance."""
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    action = Column(String(255), nullable=False, index=True)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(String(255), nullable=False)
    user_id = Column(String(36), nullable=True, index=True)
    ip_address = Column(String(45), nullable=True)

    details = Column(Text, nullable=True)
    status = Column(String(50), nullable=False, default="success")

    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index("idx_audit_action_resource", "action", "resource_type"),
        Index("idx_audit_created", "created_at"),
    )
