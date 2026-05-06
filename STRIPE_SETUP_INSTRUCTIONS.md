# Stripe Production Configuration - File Genie Pro

## Overview

This document guides you through configuring File Genie Pro's backend for Stripe production (live) mode. The backend API is already built and ready to accept your live Stripe keys.

**Timeline**: 15-20 minutes

---

## Prerequisites

- Existing Stripe account (https://stripe.com)
- Backend server deployed (or local Docker environment)
- Access to Stripe Dashboard (https://dashboard.stripe.com)

---

## Step 1: Get Live API Keys from Stripe Dashboard

### 1.1 Access API Keys

1. Go to https://dashboard.stripe.com/apikeys
2. You should see two tabs: **"Restricted keys"** and **"API keys"** (under your account settings)
3. Make sure you're viewing **Live** keys, not Test keys
4. You'll see two keys:
   - **Publishable key** - starts with `pk_live_`
   - **Secret key** - starts with `sk_live_`

### 1.2 Copy Your Keys

1. Click the **Publishable key** field
2. Copy the full key (click copy icon or select all and Ctrl+C)
3. Save it temporarily in a secure location
4. Repeat for the **Secret key**

**Security Note**: Never commit these keys to version control. They are stored in `.env` (which is .gitignored).

---

## Step 2: Update Backend Environment Variables

The backend `.env` file has been pre-created at: `backend/.env`

### 2.1 Edit the .env File

Open `backend/.env` and update these values:

```bash
# Current (incomplete):
STRIPE_PUBLIC_KEY=pk_live_
STRIPE_SECRET_KEY=sk_live_
STRIPE_WEBHOOK_SECRET=whsec_

# Update to:
STRIPE_PUBLIC_KEY=pk_live_YOUR_ACTUAL_KEY_HERE
STRIPE_SECRET_KEY=sk_live_YOUR_ACTUAL_KEY_HERE
STRIPE_WEBHOOK_SECRET=whsec_[will set in next step]
```

### 2.2 Alternative: Using Docker Environment Variables

If deploying to a server, you can set these as Docker environment variables:

```bash
# In docker-compose.yml, update the 'api' service:
environment:
  STRIPE_PUBLIC_KEY: pk_live_YOUR_KEY
  STRIPE_SECRET_KEY: sk_live_YOUR_KEY
  STRIPE_WEBHOOK_SECRET: whsec_YOUR_SECRET
```

---

## Step 3: Configure Webhook Endpoint in Stripe

### 3.1 Add New Webhook Endpoint

1. Go to https://dashboard.stripe.com/webhooks
2. Click **"Add endpoint"** button
3. Enter the endpoint URL:
   ```
   https://api.file-genie-pro/api/payments/webhook
   ```
   
   (Or if testing locally:)
   ```
   http://localhost:5000/api/payments/webhook
   ```

### 3.2 Select Events

Click "Select events" and enable these events:

1. **payment_intent.succeeded** - triggered when payment completes
2. **charge.refunded** - triggered when a charge is refunded
3. **customer.subscription.deleted** - triggered when subscription is canceled

Your webhook should now look like:

```
Endpoint URL: https://api.file-genie-pro/api/payments/webhook
Events: payment_intent.succeeded, charge.refunded, customer.subscription.deleted
Status: Active
```

### 3.3 Get Webhook Secret

1. Click on the webhook endpoint you just created
2. Scroll down to **"Signing secret"**
3. Click "Reveal" and copy the secret (starts with `whsec_`)
4. Update `.env`:
   ```
   STRIPE_WEBHOOK_SECRET=whsec_YOUR_SECRET_HERE
   ```

---

## Step 4: Verify Configuration

### 4.1 Check Environment Variables

Run the verification script:

```bash
# From the backend directory:
python scripts/test_stripe_config.py
```

Expected output:
```
✓ Publishable Key: Configured
✓ Secret Key: Configured
✓ Webhook Secret: Configured
✓ Stripe is in Live mode
```

### 4.2 Check File Permissions

```bash
# Make sure .env is not readable by others:
chmod 600 backend/.env

# Verify .env is in .gitignore:
grep -c "\.env" .gitignore
# Should return at least 1
```

---

## Step 5: Restart Backend Services

### 5.1 Using Docker (Recommended)

```bash
# Navigate to backend directory:
cd backend

# Restart the API service:
docker-compose restart api

# Verify it started successfully:
docker-compose logs api | tail -20
```

### 5.2 Using Local Python

```bash
# If running locally without Docker:
cd backend

# Install dependencies:
pip install -r requirements.txt

# Run the app:
python -m src.api.app
```

### 5.3 Verify Backend Health

```bash
# Check that the backend is running and healthy:
curl https://api.file-genie-pro/api/monitoring/health

# Expected response:
# {"status": "ok"}
```

---

## Step 6: Test Payment Flow

### 6.1 Create a Test Payment Intent

```bash
# From command line (or use your favorite HTTP client):
curl -X POST https://api.file-genie-pro/api/payments/intent \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user-001",
    "user_email": "test@example.com",
    "tier": "PRO",
    "state": "CA"
  }'
```

**Expected Response** (success):
```json
{
  "success": true,
  "intent_id": "pi_XXXXX",
  "client_secret": "pi_XXXXX_secret_XXXXX",
  "amount": 4999,
  "tax_amount": 362,
  "total": 5361,
  "message": "Payment intent created"
}
```

**Expected Response** (if missing keys):
```json
{
  "success": false,
  "message": "Invalid request: API Key Error"
}
```

### 6.2 Monitor in Stripe Dashboard

1. Go to https://dashboard.stripe.com/payments
2. Look for the test payment you just created
3. Status should show as "Requires payment method" (waiting for frontend)
4. When a real payment is completed, status changes to "Succeeded"

---

## Step 7: Verify Webhook Delivery

### 7.1 Test Webhook in Stripe Dashboard

1. Go to https://dashboard.stripe.com/webhooks
2. Click on your webhook endpoint
3. Scroll to **"Send test event"**
4. Select "payment_intent.succeeded"
5. Click "Send test event"

### 7.2 Check Logs

```bash
# View backend logs to confirm webhook was received:
docker-compose logs api | grep -i "webhook\|payment"
```

Expected log entry:
```
INFO: Webhook event processed successfully
```

---

## Troubleshooting

### Issue: "Invalid API Key" Error

**Cause**: API keys not set in .env
**Solution**:
1. Double-check keys copied from Stripe Dashboard
2. Verify keys start with `pk_live_` and `sk_live_` (not `pk_test_`)
3. Make sure .env file was reloaded (restart Docker)

### Issue: Webhook Not Receiving Events

**Cause**: Webhook URL is unreachable or signature verification failing
**Solution**:
1. Verify endpoint URL is correct: `https://api.file-genie-pro/api/payments/webhook`
2. Check that webhook secret is correct in .env
3. Verify backend is running and accessible: `curl https://api.file-genie-pro/api/monitoring/health`
4. Check firewall rules allow HTTPS on port 443

### Issue: Payment Intent Creation Fails

**Cause**: Various reasons (invalid tier, missing state, API issue)
**Solution**:
1. Check request payload has all required fields
2. Verify tier is valid: "FREE", "PRO", "ENTERPRISE"
3. Review backend logs: `docker-compose logs api | tail -50`

### Issue: "certificate verify failed"

**Cause**: Self-signed SSL certificate (if using local testing)
**Solution**:
1. For development: use `http://localhost:5000` instead
2. For production: ensure valid SSL certificate installed

---

## Configuration Checklist

Before launching, confirm:

- [ ] Stripe account created and verified
- [ ] Live API keys obtained from Stripe Dashboard
- [ ] Webhook endpoint added with correct URL
- [ ] Webhook events selected (payment_intent.succeeded, charge.refunded, customer.subscription.deleted)
- [ ] Webhook secret obtained
- [ ] Backend .env file updated with all keys
- [ ] .env file protected (chmod 600)
- [ ] Backend restarted (docker-compose restart)
- [ ] Health check passes: `curl https://api.file-genie-pro/api/monitoring/health`
- [ ] Payment intent test successful
- [ ] Webhook delivery test successful

---

## Backend API Endpoints

### Payment Endpoints

#### Create Payment Intent
```
POST /api/payments/intent
Content-Type: application/json

{
  "user_id": "string",
  "user_email": "string",
  "tier": "PRO|ENTERPRISE|FREE",
  "state": "CA"  // optional, for tax calculation
}

Response:
{
  "success": boolean,
  "intent_id": "pi_XXXXX",
  "client_secret": "pi_XXXXX_secret_XXXXX",
  "amount": 4999,
  "tax_amount": 362,
  "total": 5361
}
```

#### Webhook Receiver
```
POST /api/payments/webhook
Header: Stripe-Signature: [webhook signature]
Content-Type: application/json

{
  "type": "payment_intent.succeeded|charge.refunded|customer.subscription.deleted",
  "data": { ... Stripe event data ... }
}
```

#### Health Check
```
GET /api/monitoring/health

Response:
{
  "status": "ok"
}
```

---

## Production Deployment Checklist

When deploying to production:

1. **Security**:
   - Ensure .env is not accessible via web
   - Use strong SECRET_KEY value
   - Enable HTTPS only
   - Set DEBUG=False

2. **Database**:
   - Use PostgreSQL (not SQLite)
   - Enable backups
   - Set up connection pooling

3. **Monitoring**:
   - Enable error tracking (Sentry)
   - Monitor payment failures
   - Set up alerts for webhook failures

4. **Documentation**:
   - Create API documentation for frontend
   - Document webhook event handlers
   - Create runbook for common issues

---

## Support

For issues with Stripe configuration:
- Stripe Docs: https://stripe.com/docs
- Stripe Support: https://support.stripe.com

For backend API issues:
- Backend logs: `docker-compose logs api`
- Health endpoint: `https://api.file-genie-pro/api/monitoring/health`
- Metrics: `https://api.file-genie-pro/api/monitoring/metrics`

---

**Last Updated**: May 2026
**Status**: Production Ready
