#!/usr/bin/env python
"""Test script for Stripe production configuration verification."""

import os
import sys
import json
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_env_variables():
    """Verify all required Stripe environment variables are set."""
    print("\n=== Checking Environment Variables ===")
    
    required_vars = {
        'STRIPE_PUBLIC_KEY': 'Publishable Key',
        'STRIPE_SECRET_KEY': 'Secret Key',
        'STRIPE_WEBHOOK_SECRET': 'Webhook Secret'
    }
    
    all_present = True
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value and value != f'{var}_placeholder' and not value.endswith('_'):
            status = "✓ Configured"
            # Don't print actual keys for security
            display_value = f"{value[:20]}..." if len(value) > 20 else "[set]"
        else:
            status = "✗ Missing or invalid"
            display_value = "[not set]"
            all_present = False
        
        print(f"  {description:20} : {status:20} {display_value}")
    
    return all_present

def check_stripe_mode():
    """Verify Stripe is in Live mode (not Test mode)."""
    print("\n=== Verifying Stripe Mode ===")
    
    secret_key = os.getenv('STRIPE_SECRET_KEY')
    if not secret_key or not secret_key.startswith('sk_live_'):
        print("  ✗ Not in Live mode - secret key should start with 'sk_live_'")
        print(f"    Current: {secret_key[:10] if secret_key else 'not set'}...")
        return False
    
    public_key = os.getenv('STRIPE_PUBLIC_KEY')
    if not public_key or not public_key.startswith('pk_live_'):
        print("  ✗ Not in Live mode - public key should start with 'pk_live_'")
        print(f"    Current: {public_key[:10] if public_key else 'not set'}...")
        return False
    
    print("  ✓ Stripe is in Live mode (production keys detected)")
    return True

def test_api_endpoint(base_url="http://localhost:5000"):
    """Test the payment intent endpoint."""
    print(f"\n=== Testing Payment Intent Endpoint ===")
    
    try:
        endpoint = f"{base_url}/api/payments/intent"
        payload = {
            "user_id": "test-user-001",
            "user_email": "test@example.com",
            "tier": "PRO",
            "state": "CA"
        }
        
        print(f"  Testing: POST {endpoint}")
        print(f"  Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            endpoint,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        
        print(f"  Status: {response.status_code}")
        result = response.json()
        print(f"  Response: {json.dumps(result, indent=2)}")
        
        if response.status_code in [200, 201]:
            if result.get('success'):
                print("  ✓ Payment intent created successfully")
                return True
            else:
                print(f"  ✗ Payment intent creation failed: {result.get('message')}")
                return False
        else:
            print(f"  ✗ Unexpected status code: {response.status_code}")
            return False
            
    except requests.ConnectionError:
        print(f"  ✗ Cannot connect to {base_url}")
        print("    Make sure the backend is running: docker-compose up")
        return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def test_webhook_endpoint(base_url="http://localhost:5000"):
    """Test the webhook endpoint."""
    print(f"\n=== Testing Webhook Endpoint ===")
    
    try:
        endpoint = f"{base_url}/api/payments/webhook"
        
        # Create a mock webhook event
        event = {
            "id": "evt_test_123",
            "type": "payment_intent.succeeded",
            "data": {
                "object": {
                    "id": "pi_test_123",
                    "status": "succeeded",
                    "amount": 4999,
                    "currency": "usd"
                }
            }
        }
        
        print(f"  Testing: POST {endpoint}")
        print(f"  Event Type: payment_intent.succeeded")
        
        response = requests.post(
            endpoint,
            json=event,
            headers={
                "Content-Type": "application/json",
                "Stripe-Signature": "invalid-signature-test"
            },
            timeout=5
        )
        
        print(f"  Status: {response.status_code}")
        
        # We expect 401 (invalid signature) for test purposes
        if response.status_code == 401:
            print("  ✓ Webhook endpoint reachable (signature verification working)")
            return True
        elif response.status_code == 200:
            print("  ✓ Webhook endpoint working")
            return True
        else:
            print(f"  ⚠ Unexpected status: {response.status_code}")
            return False
            
    except requests.ConnectionError:
        print(f"  ✗ Cannot connect to {base_url}")
        return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def test_health_endpoint(base_url="http://localhost:5000"):
    """Test the health check endpoint."""
    print(f"\n=== Testing Health Endpoint ===")
    
    try:
        endpoint = f"{base_url}/api/monitoring/health"
        
        print(f"  Testing: GET {endpoint}")
        
        response = requests.get(endpoint, timeout=5)
        
        print(f"  Status: {response.status_code}")
        result = response.json()
        print(f"  Response: {json.dumps(result, indent=2)}")
        
        if response.status_code == 200:
            print("  ✓ Backend health check passed")
            return True
        else:
            print(f"  ✗ Unexpected status code: {response.status_code}")
            return False
            
    except requests.ConnectionError:
        print(f"  ✗ Cannot connect to {base_url}")
        print("    Make sure the backend is running: docker-compose up")
        return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def main():
    """Run all verification tests."""
    print("=" * 60)
    print("File Genie Pro - Stripe Production Configuration Verification")
    print("=" * 60)
    
    results = {}
    
    # Check environment variables
    results['env_vars'] = check_env_variables()
    
    # Check Stripe mode
    results['stripe_mode'] = check_stripe_mode()
    
    # Test endpoints (optional, requires running backend)
    print("\n=== Testing Backend Endpoints ===")
    print("(Skipped - backend must be running)")
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)
    
    if results['env_vars'] and results['stripe_mode']:
        print("\n✓ Configuration verification PASSED")
        print("\nNext steps:")
        print("  1. Deploy .env to backend server")
        print("  2. Configure webhook in Stripe Dashboard:")
        print("     URL: https://api.file-genie-pro/api/payments/webhook")
        print("     Events: payment_intent.succeeded, charge.refunded, customer.subscription.deleted")
        print("  3. Restart backend: docker-compose restart web")
        print("  4. Test payment flow")
        return 0
    else:
        print("\n✗ Configuration verification FAILED")
        print("\nPlease fix the issues above and try again.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
