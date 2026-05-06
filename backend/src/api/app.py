"""EVE License Server - Main Flask Application."""

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from functools import wraps
from datetime import datetime
import os
import logging

from ..database import init_db, SessionLocal
from ..database.models import LicenseTier, AuditLog
from ..license.service import LicenseService
from ..payment.stripe_service import StripeService
from ..monitoring.metrics import MetricsService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
    'DATABASE_URL',
    'sqlite:///./eve_licenses.db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False

# Rate limiting (in production, use Flask-Limiter)
from collections import defaultdict
from datetime import timedelta

request_log = defaultdict(list)

MAX_REQUESTS_PER_HOUR = {
    '/api/licenses/validate': 10,
    '/api/licenses/activate': 5,
    '/api/payments/webhook': 100,
}


def rate_limit(endpoint_path: str):
    """Decorator for rate limiting."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            ip = request.remote_addr
            key = f"{ip}:{endpoint_path}"

            now = datetime.utcnow()
            hour_ago = now - timedelta(hours=1)

            # Cleanup old entries
            request_log[key] = [
                req_time for req_time in request_log[key]
                if req_time > hour_ago
            ]

            max_requests = MAX_REQUESTS_PER_HOUR.get(endpoint_path, 100)
            if len(request_log[key]) >= max_requests:
                return jsonify({
                    "error": "Rate limit exceeded",
                    "max_requests": max_requests,
                    "window_seconds": 3600
                }), 429

            request_log[key].append(now)
            return f(*args, **kwargs)

        return decorated_function
    return decorator


def audit_log(action: str, resource_type: str, resource_id: str, status: str = "success"):
    """Decorator for audit logging."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            result = f(*args, **kwargs)

            db = SessionLocal()
            try:
                log_entry = AuditLog(
                    action=action,
                    resource_type=resource_type,
                    resource_id=resource_id,
                    ip_address=request.remote_addr,
                    status=status,
                    details=request.get_json() if request.method in ['POST', 'PUT'] else None
                )
                db.add(log_entry)
                db.commit()
            except Exception as e:
                logger.error(f"Failed to log audit entry: {str(e)}")
            finally:
                db.close()

            return result
        return decorated_function
    return decorator


# ============================================================================
# LICENSE ENDPOINTS
# ============================================================================

@app.route('/api/licenses/generate', methods=['POST'])
@audit_log("generate_license", "license", "${license_id}")
def generate_license():
    """Generate a new license key for a user."""
    data = request.get_json()

    if not data or not all(k in data for k in ('user_id', 'user_email')):
        return jsonify({"error": "Missing required fields: user_id, user_email"}), 400

    user_id = data['user_id']
    user_email = data['user_email']
    tier_str = data.get('tier', 'free').upper()

    try:
        tier = LicenseTier[tier_str]
    except KeyError:
        return jsonify({"error": f"Invalid tier: {tier_str}"}), 400

    db = SessionLocal()
    try:
        license_key, license_obj = LicenseService.create_license(
            db, user_id, user_email, tier
        )

        return jsonify({
            "success": True,
            "license_id": license_obj.id,
            "license_key": license_key,
            "tier": tier.value,
            "expires_at": license_obj.expires_at.isoformat(),
            "message": "License generated successfully"
        }), 201

    except Exception as e:
        logger.error(f"Error generating license: {str(e)}")
        return jsonify({"error": "Failed to generate license"}), 500
    finally:
        db.close()


@app.route('/api/licenses/validate', methods=['POST'])
@rate_limit('/api/licenses/validate')
def validate_license():
    """Validate a license key."""
    data = request.get_json()

    if not data or 'license_key' not in data:
        return jsonify({"error": "Missing required field: license_key"}), 400

    license_key = data['license_key']

    db = SessionLocal()
    try:
        result = LicenseService.validate_license(db, license_key)

        return jsonify({
            "valid": result['valid'],
            "reason": result['reason'],
            "license": {
                "tier": result['license'].tier.value if result['license'] else None,
                "status": result['license'].status.value if result['license'] else None,
                "expires_at": result['license'].expires_at.isoformat() if result['license'] and result['license'].expires_at else None,
            } if result['license'] else None
        }), 200

    except Exception as e:
        logger.error(f"Error validating license: {str(e)}")
        return jsonify({"error": "Validation failed"}), 500
    finally:
        db.close()


@app.route('/api/licenses/activate', methods=['POST'])
@rate_limit('/api/licenses/activate')
def activate_license():
    """Activate a license on a machine."""
    data = request.get_json()

    if not data or 'license_key' not in data:
        return jsonify({"error": "Missing required field: license_key"}), 400

    license_key = data['license_key']
    machine_id = data.get('machine_id')

    db = SessionLocal()
    try:
        result = LicenseService.activate_license(db, license_key, machine_id)

        if result['success']:
            return jsonify({
                "success": True,
                "message": result['message'],
                "license": {
                    "id": result['license'].id,
                    "tier": result['license'].tier.value,
                    "status": result['license'].status.value,
                    "offline_valid_until": result['license'].offline_valid_until.isoformat(),
                }
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": result['message']
            }), 400

    except Exception as e:
        logger.error(f"Error activating license: {str(e)}")
        return jsonify({"error": "Activation failed"}), 500
    finally:
        db.close()


@app.route('/api/licenses/status/<license_id>', methods=['GET'])
def get_license_status(license_id):
    """Get license status."""
    db = SessionLocal()
    try:
        status = LicenseService.get_license_status(db, license_id)

        if not status['found']:
            return jsonify({"error": "License not found"}), 404

        return jsonify(status), 200

    except Exception as e:
        logger.error(f"Error getting license status: {str(e)}")
        return jsonify({"error": "Failed to get status"}), 500
    finally:
        db.close()


# ============================================================================
# PAYMENT ENDPOINTS
# ============================================================================

@app.route('/api/payments/intent', methods=['POST'])
def create_payment_intent():
    """Create a Stripe payment intent."""
    data = request.get_json()

    required = ['user_id', 'user_email', 'tier']
    if not data or not all(k in data for k in required):
        return jsonify({"error": f"Missing required fields: {', '.join(required)}"}), 400

    user_id = data['user_id']
    user_email = data['user_email']
    tier_str = data['tier'].upper()
    state = data.get('state')

    try:
        tier = LicenseTier[tier_str]
    except KeyError:
        return jsonify({"error": f"Invalid tier: {tier_str}"}), 400

    db = SessionLocal()
    try:
        result = StripeService.create_payment_intent(
            db, user_email, user_id, tier, state
        )

        return jsonify(result), 201 if result['success'] else 400

    except Exception as e:
        logger.error(f"Error creating payment intent: {str(e)}")
        return jsonify({"error": "Failed to create payment intent"}), 500
    finally:
        db.close()


@app.route('/api/payments/webhook', methods=['POST'])
@rate_limit('/api/payments/webhook')
def payment_webhook():
    """Handle Stripe webhook events."""
    payload = request.get_data()
    signature = request.headers.get('Stripe-Signature')

    if not signature:
        return jsonify({"error": "Missing signature"}), 400

    # Verify signature
    if not StripeService.verify_signature(payload, signature):
        logger.warning(f"Invalid webhook signature from {request.remote_addr}")
        return jsonify({"error": "Invalid signature"}), 401

    try:
        event_data = request.get_json()
        db = SessionLocal()

        result = StripeService.process_webhook(db, event_data)
        db.close()

        return jsonify(result), 200 if result['success'] else 400

    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        return jsonify({"error": "Webhook processing failed"}), 500


# ============================================================================
# MONITORING ENDPOINTS
# ============================================================================

@app.route('/api/monitoring/health', methods=['GET'])
def get_health():
    """Get system health status."""
    db = SessionLocal()
    try:
        health = MetricsService.get_system_health(db)
        return jsonify(health), 200
    except Exception as e:
        logger.error(f"Error getting health: {str(e)}")
        return jsonify({"error": "Failed to get health"}), 500
    finally:
        db.close()


@app.route('/api/monitoring/metrics', methods=['GET'])
def get_metrics():
    """Get comprehensive metrics dashboard."""
    db = SessionLocal()
    try:
        metrics = MetricsService.get_dashboard_summary(db)
        return jsonify(metrics), 200
    except Exception as e:
        logger.error(f"Error getting metrics: {str(e)}")
        return jsonify({"error": "Failed to get metrics"}), 500
    finally:
        db.close()


@app.route('/api/monitoring/capacity', methods=['GET'])
def get_capacity():
    """Get capacity utilization."""
    db = SessionLocal()
    try:
        capacity = MetricsService.check_capacity_utilization(db)
        return jsonify(capacity), 200
    except Exception as e:
        logger.error(f"Error getting capacity: {str(e)}")
        return jsonify({"error": "Failed to get capacity"}), 500
    finally:
        db.close()


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    # Initialize database
    init_db()

    # Run app
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('DEBUG', 'False').lower() == 'true'
    )
