"""Configuration settings for EVE License Server."""

import os
from datetime import timedelta

class Config:
    """Base configuration."""

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'sqlite:///./eve_licenses.db'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_POOL_SIZE = 10
    SQLALCHEMY_POOL_RECYCLE = 3600

    # Server
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    API_KEY = os.getenv('API_KEY', 'dev-api-key')

    # Stripe
    STRIPE_PUBLIC_KEY = os.getenv('STRIPE_PUBLIC_KEY', 'pk_test_')
    STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY', 'sk_test_')
    STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET', '')

    # License Configuration
    LICENSE_OFFLINE_VALIDITY_DAYS = 30
    LICENSE_FREE_VALIDITY_DAYS = 365
    LICENSE_PRO_VALIDITY_DAYS = 365
    LICENSE_ENTERPRISE_VALIDITY_DAYS = 730

    # Payment Pricing (in cents)
    TIER_PRICES = {
        'free': 0,
        'pro': 4999,
        'enterprise': 29999,
    }

    # Tax Configuration
    TAX_RATES = {
        'CA': 0.0725,
        'NY': 0.08,
        'TX': 0.0625,
        'WA': 0.065,
        'FL': 0.06,
        'PA': 0.06,
        'IL': 0.0625,
        'OH': 0.0575,
        'GA': 0.07,
        'NC': 0.075,
    }

    # Rate Limiting
    RATE_LIMITS = {
        'validate_license': (10, timedelta(hours=1)),
        'activate_license': (5, timedelta(hours=1)),
        'create_payment': (20, timedelta(hours=1)),
        'payment_webhook': (100, timedelta(hours=1)),
    }

    # Monitoring & Alerts
    UPTIME_CHECK_INTERVAL_SECONDS = 60
    UPTIME_ALERT_THRESHOLD_SECONDS = 300  # 5 minutes
    LICENSE_VALIDATION_TARGET_MS = 500
    PAYMENT_INTENT_TARGET_MS = 2000

    # Capacity Planning
    BASELINE_CAPACITY_USERS = 10000
    WARNING_UTILIZATION_PERCENT = 70
    CRITICAL_UTILIZATION_PERCENT = 80

    # Email Configuration
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    FROM_EMAIL = os.getenv('FROM_EMAIL', 'noreply@eve-optimizer.com')

    # Error Tracking
    SENTRY_DSN = os.getenv('SENTRY_DSN', '')
    ERROR_TRACKING_ENABLED = os.getenv('ERROR_TRACKING_ENABLED', 'true').lower() == 'true'

    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', '/var/log/eve_license_server.log')


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    TESTING = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    """Testing configuration."""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


def get_config():
    """Get configuration based on environment."""
    env = os.getenv('ENVIRONMENT', 'development').lower()

    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig,
    }

    return configs.get(env, DevelopmentConfig)
