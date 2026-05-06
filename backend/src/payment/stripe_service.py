"""Stripe payment processing integration."""

import stripe
import os
from datetime import datetime
from sqlalchemy.orm import Session

from ..database.models import Payment, LicenseTier, License
from ..license.service import LicenseService

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_placeholder")


class StripeService:
    """Service for handling Stripe payments."""

    TIER_PRICES = {
        LicenseTier.FREE: 0,
        LicenseTier.PRO: 4999,  # $49.99 in cents
        LicenseTier.ENTERPRISE: 29999,  # $299.99 in cents
    }

    TAX_RATES = {
        "CA": 0.0725,
        "NY": 0.08,
        "TX": 0.0625,
        "WA": 0.065,
        # Add more states as needed
    }

    @staticmethod
    def calculate_tax(amount_cents: int, state_code: str = None) -> float:
        """Calculate sales tax based on state."""
        if not state_code:
            return 0.0

        tax_rate = StripeService.TAX_RATES.get(state_code, 0.0)
        return (amount_cents / 100) * tax_rate

    @staticmethod
    def create_payment_intent(
        db: Session,
        user_email: str,
        user_id: str,
        tier: LicenseTier,
        state_code: str = None
    ) -> dict:
        """Create a Stripe payment intent."""
        amount = StripeService.TIER_PRICES.get(tier, 0)

        if amount == 0:
            return {
                "success": True,
                "intent_id": None,
                "message": "Free tier - no payment required",
                "license_key": None
            }

        tax_amount = StripeService.calculate_tax(amount, state_code)

        try:
            intent = stripe.PaymentIntent.create(
                amount=int(amount + (tax_amount * 100)),
                currency="usd",
                metadata={
                    "user_email": user_email,
                    "user_id": user_id,
                    "tier": tier.value,
                    "state": state_code or "UNKNOWN"
                }
            )

            # Record payment attempt in database
            payment = Payment(
                stripe_payment_id=intent.id,
                user_id=user_id,
                user_email=user_email,
                amount=amount / 100,  # Convert to dollars
                tier=tier,
                status="pending",
                tax_amount=tax_amount,
                tax_jurisdiction=state_code
            )
            db.add(payment)
            db.commit()

            return {
                "success": True,
                "intent_id": intent.id,
                "client_secret": intent.client_secret,
                "amount": amount,
                "tax_amount": int(tax_amount * 100),
                "total": int(amount + (tax_amount * 100)),
                "message": "Payment intent created"
            }
        except stripe.error.CardError as e:
            return {
                "success": False,
                "message": f"Card error: {e.user_message}",
                "error_code": e.code
            }
        except stripe.error.InvalidRequestError as e:
            return {
                "success": False,
                "message": f"Invalid request: {str(e)}",
                "error_code": "invalid_request"
            }

    @staticmethod
    def process_webhook(
        db: Session,
        event_data: dict
    ) -> dict:
        """Process Stripe webhook event (payment confirmed)."""
        event_type = event_data.get("type")

        if event_type == "payment_intent.succeeded":
            intent_id = event_data["data"]["object"]["id"]
            return StripeService._handle_payment_success(db, intent_id)

        elif event_type == "payment_intent.payment_failed":
            intent_id = event_data["data"]["object"]["id"]
            return StripeService._handle_payment_failure(db, intent_id)

        elif event_type == "charge.refunded":
            payment_id = event_data["data"]["object"]["payment_intent"]
            return StripeService._handle_refund(db, payment_id)

        return {
            "success": False,
            "message": f"Unhandled event type: {event_type}"
        }

    @staticmethod
    def _handle_payment_success(db: Session, intent_id: str) -> dict:
        """Handle successful payment."""
        payment = db.query(Payment).filter(
            Payment.stripe_payment_id == intent_id
        ).first()

        if not payment:
            return {
                "success": False,
                "message": "Payment record not found"
            }

        # Generate license
        license_key, license_obj = LicenseService.create_license(
            db,
            user_id=payment.user_id,
            user_email=payment.user_email,
            tier=payment.tier
        )

        # Update payment record
        payment.status = "completed"
        payment.completed_at = datetime.utcnow()
        payment.license_id = license_obj.id
        db.commit()

        return {
            "success": True,
            "message": "Payment processed successfully",
            "license_key": license_key,
            "license_id": license_obj.id,
            "tier": payment.tier.value
        }

    @staticmethod
    def _handle_payment_failure(db: Session, intent_id: str) -> dict:
        """Handle failed payment."""
        payment = db.query(Payment).filter(
            Payment.stripe_payment_id == intent_id
        ).first()

        if not payment:
            return {
                "success": False,
                "message": "Payment record not found"
            }

        payment.status = "failed"
        db.commit()

        return {
            "success": True,
            "message": "Payment failure recorded"
        }

    @staticmethod
    def _handle_refund(db: Session, payment_id: str) -> dict:
        """Handle refund."""
        payment = db.query(Payment).filter(
            Payment.stripe_payment_id == payment_id
        ).first()

        if not payment:
            return {
                "success": False,
                "message": "Payment record not found"
            }

        payment.status = "refunded"

        # Revoke associated license
        if payment.license_id:
            license_obj = db.query(License).filter(
                License.id == payment.license_id
            ).first()
            if license_obj:
                license_obj.status = "revoked"

        db.commit()

        return {
            "success": True,
            "message": "Refund processed and license revoked"
        }

    @staticmethod
    def verify_signature(payload: bytes, signature: str) -> bool:
        """Verify Stripe webhook signature."""
        webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET")
        if not webhook_secret:
            return False

        try:
            stripe.Webhook.construct_event(payload, signature, webhook_secret)
            return True
        except ValueError:
            return False
        except stripe.error.SignatureVerificationError:
            return False
