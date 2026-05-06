"""License generation, validation, and management service."""

import secrets
import string
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
import hashlib
import hmac

from ..database.models import License, LicenseTier, LicenseStatus, User


class LicenseService:
    """Service for managing license keys."""

    OFFLINE_VALIDITY_DAYS = 30
    LICENSE_KEY_LENGTH = 32
    TIER_VALIDITY_DAYS = {
        LicenseTier.FREE: 365,
        LicenseTier.PRO: 365,
        LicenseTier.ENTERPRISE: 730,
    }

    @staticmethod
    def generate_license_key() -> str:
        """Generate a cryptographically secure license key."""
        chars = string.ascii_uppercase + string.digits
        key_part1 = ''.join(secrets.choice(chars) for _ in range(8))
        key_part2 = ''.join(secrets.choice(chars) for _ in range(8))
        key_part3 = ''.join(secrets.choice(chars) for _ in range(8))
        key_part4 = ''.join(secrets.choice(chars) for _ in range(8))
        return f"{key_part1}-{key_part2}-{key_part3}-{key_part4}"

    @staticmethod
    def hash_license_key(key: str) -> str:
        """Hash license key for storage."""
        return hashlib.sha256(key.encode()).hexdigest()

    @staticmethod
    def verify_license_key(plain_key: str, hashed_key: str) -> bool:
        """Verify license key against stored hash."""
        return hmac.compare_digest(LicenseService.hash_license_key(plain_key), hashed_key)

    @staticmethod
    def create_license(
        db: Session,
        user_id: str,
        user_email: str,
        tier: LicenseTier = LicenseTier.FREE
    ) -> tuple[str, License]:
        """
        Create a new license for a user.
        Returns: (license_key, license_object)
        """
        license_key = LicenseService.generate_license_key()
        validity_days = LicenseService.TIER_VALIDITY_DAYS.get(tier, 365)
        expires_at = datetime.utcnow() + timedelta(days=validity_days)

        license_obj = License(
            license_key=license_key,
            user_id=user_id,
            user_email=user_email,
            tier=tier,
            status=LicenseStatus.INACTIVE,
            expires_at=expires_at,
        )

        db.add(license_obj)
        db.commit()
        db.refresh(license_obj)

        return license_key, license_obj

    @staticmethod
    def validate_license(db: Session, license_key: str) -> dict:
        """
        Validate a license key.
        Returns: {valid: bool, license: License | None, reason: str}
        """
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()

        if not license_obj:
            return {
                "valid": False,
                "license": None,
                "reason": "License key not found"
            }

        # Check expiration
        if license_obj.status == LicenseStatus.EXPIRED:
            return {
                "valid": False,
                "license": license_obj,
                "reason": "License has expired"
            }

        if license_obj.status == LicenseStatus.REVOKED:
            return {
                "valid": False,
                "license": license_obj,
                "reason": "License has been revoked"
            }

        if license_obj.expires_at and datetime.utcnow() > license_obj.expires_at:
            license_obj.status = LicenseStatus.EXPIRED
            db.commit()
            return {
                "valid": False,
                "license": license_obj,
                "reason": "License has expired"
            }

        # Check offline validity (30-day offline window)
        if license_obj.offline_valid_until:
            if datetime.utcnow() > license_obj.offline_valid_until:
                return {
                    "valid": False,
                    "license": license_obj,
                    "reason": "Offline validity window expired"
                }

        # Update validation tracking
        license_obj.validation_count += 1
        license_obj.last_validated_at = datetime.utcnow()
        db.commit()

        return {
            "valid": True,
            "license": license_obj,
            "reason": "License is valid"
        }

    @staticmethod
    def activate_license(
        db: Session,
        license_key: str,
        machine_id: str = None
    ) -> dict:
        """
        Activate a license key for a machine.
        Returns: {success: bool, license: License | None, message: str}
        """
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()

        if not license_obj:
            return {
                "success": False,
                "license": None,
                "message": "License key not found"
            }

        if license_obj.status == LicenseStatus.ACTIVE:
            return {
                "success": False,
                "license": license_obj,
                "message": "License is already active"
            }

        if license_obj.status == LicenseStatus.EXPIRED:
            return {
                "success": False,
                "license": license_obj,
                "message": "Cannot activate expired license"
            }

        if license_obj.status == LicenseStatus.REVOKED:
            return {
                "success": False,
                "license": license_obj,
                "message": "License has been revoked"
            }

        # Activate license
        license_obj.status = LicenseStatus.ACTIVE
        license_obj.activated_at = datetime.utcnow()
        license_obj.machine_id = machine_id
        license_obj.offline_valid_until = datetime.utcnow() + timedelta(
            days=LicenseService.OFFLINE_VALIDITY_DAYS
        )
        license_obj.activation_count += 1

        db.commit()
        db.refresh(license_obj)

        return {
            "success": True,
            "license": license_obj,
            "message": "License activated successfully"
        }

    @staticmethod
    def get_license_status(db: Session, license_key: str) -> dict:
        """Get detailed license status."""
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()

        if not license_obj:
            return {"found": False, "status": None}

        is_expired = (
            license_obj.expires_at and
            datetime.utcnow() > license_obj.expires_at
        )

        return {
            "found": True,
            "license_id": license_obj.id,
            "user_email": license_obj.user_email,
            "tier": license_obj.tier.value,
            "status": license_obj.status.value,
            "activated": license_obj.status == LicenseStatus.ACTIVE,
            "is_expired": is_expired,
            "expires_at": license_obj.expires_at.isoformat() if license_obj.expires_at else None,
            "activated_at": license_obj.activated_at.isoformat() if license_obj.activated_at else None,
            "offline_valid_until": license_obj.offline_valid_until.isoformat() if license_obj.offline_valid_until else None,
            "activation_count": license_obj.activation_count,
            "validation_count": license_obj.validation_count,
        }

    @staticmethod
    def revoke_license(db: Session, license_key: str, reason: str = "") -> dict:
        """Revoke a license key."""
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()

        if not license_obj:
            return {
                "success": False,
                "message": "License key not found"
            }

        license_obj.status = LicenseStatus.REVOKED
        license_obj.metadata = reason
        db.commit()

        return {
            "success": True,
            "message": "License revoked successfully"
        }

    @staticmethod
    def renew_license(db: Session, license_key: str, tier: LicenseTier) -> dict:
        """Renew a license with extended expiry."""
        license_obj = db.query(License).filter(
            License.license_key == license_key
        ).first()

        if not license_obj:
            return {
                "success": False,
                "message": "License key not found"
            }

        validity_days = LicenseService.TIER_VALIDITY_DAYS.get(tier, 365)
        license_obj.expires_at = datetime.utcnow() + timedelta(days=validity_days)
        license_obj.tier = tier
        license_obj.status = LicenseStatus.ACTIVE

        db.commit()
        db.refresh(license_obj)

        return {
            "success": True,
            "message": "License renewed successfully",
            "expires_at": license_obj.expires_at.isoformat()
        }
