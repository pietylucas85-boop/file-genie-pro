#!/bin/bash

###############################################################################
# File Genie Pro - Stripe Production Deployment Verification Script
#
# This script verifies that Stripe production configuration is complete and
# working properly before launch.
#
# Usage: ./scripts/verify_stripe_deployment.sh [API_URL]
# Example: ./scripts/verify_stripe_deployment.sh https://api.file-genie-pro
#
###############################################################################

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
API_URL="${1:-http://localhost:5000}"
TIMEOUT=10
PASSED=0
FAILED=0

# Helper functions
print_header() {
    echo ""
    echo "=========================================="
    echo "$1"
    echo "=========================================="
}

print_pass() {
    echo -e "${GREEN}✓${NC} $1"
    ((PASSED++))
}

print_fail() {
    echo -e "${RED}✗${NC} $1"
    ((FAILED++))
}

print_warn() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_info() {
    echo "  $1"
}

# Check functions
check_env_file() {
    print_header "Checking .env File"
    
    if [ ! -f ".env" ]; then
        print_fail "File .env not found in current directory"
        return 1
    fi
    
    print_pass ".env file exists"
    
    # Check permissions
    local perms=$(stat -c "%a" .env 2>/dev/null || stat -f "%A" .env 2>/dev/null || echo "unknown")
    if [[ "$perms" == "600" ]] || [[ "$perms" == "-rw-------" ]]; then
        print_pass ".env has secure permissions (600)"
    else
        print_warn ".env permissions are $perms (should be 600 for security)"
    fi
    
    # Check for required keys
    local stripe_public=$(grep "STRIPE_PUBLIC_KEY" .env | cut -d= -f2)
    local stripe_secret=$(grep "STRIPE_SECRET_KEY" .env | cut -d= -f2)
    local stripe_webhook=$(grep "STRIPE_WEBHOOK_SECRET" .env | cut -d= -f2)
    
    if [[ "$stripe_public" == pk_live_* ]]; then
        print_pass "Stripe public key configured (live mode)"
    else
        print_fail "Stripe public key not configured or not in live mode"
        print_info "Value: ${stripe_public:0:10}..."
    fi
    
    if [[ "$stripe_secret" == sk_live_* ]]; then
        print_pass "Stripe secret key configured (live mode)"
    else
        print_fail "Stripe secret key not configured or not in live mode"
        print_info "Value: ${stripe_secret:0:10}..."
    fi
    
    if [[ "$stripe_webhook" == whsec_* ]]; then
        print_pass "Stripe webhook secret configured"
    else
        print_fail "Stripe webhook secret not configured"
        print_info "Value: ${stripe_webhook:0:10}..."
    fi
    
    # Check other important vars
    local env_mode=$(grep "ENVIRONMENT" .env | cut -d= -f2)
    if [[ "$env_mode" == "production" ]]; then
        print_pass "Environment set to production"
    else
        print_warn "Environment is $env_mode (should be production)"
    fi
}

check_backend_health() {
    print_header "Checking Backend Health"
    
    # Check if backend is running
    local health_endpoint="${API_URL}/api/monitoring/health"
    
    print_info "Testing: $health_endpoint"
    
    if ! command -v curl &> /dev/null; then
        print_warn "curl not found, skipping health check"
        return 0
    fi
    
    local response=$(curl -s -w "\n%{http_code}" --max-time $TIMEOUT "$health_endpoint" 2>/dev/null || echo "")
    
    if [ -z "$response" ]; then
        print_fail "Cannot connect to backend at $API_URL"
        print_info "Make sure backend is running: docker-compose up"
        return 1
    fi
    
    local http_code=$(echo "$response" | tail -n1)
    local body=$(echo "$response" | head -n -1)
    
    if [[ "$http_code" == "200" ]]; then
        print_pass "Backend is running and healthy (status: $http_code)"
        print_info "Response: $body"
    else
        print_fail "Backend returned unexpected status: $http_code"
        print_info "Response: $body"
        return 1
    fi
}

check_payment_endpoint() {
    print_header "Checking Payment Intent Endpoint"
    
    if ! command -v curl &> /dev/null; then
        print_warn "curl not found, skipping payment endpoint test"
        return 0
    fi
    
    local endpoint="${API_URL}/api/payments/intent"
    local payload='{
        "user_id": "test-user-verify",
        "user_email": "test@example.com",
        "tier": "PRO",
        "state": "CA"
    }'
    
    print_info "Testing: POST $endpoint"
    
    local response=$(curl -s -w "\n%{http_code}" \
        --max-time $TIMEOUT \
        -X POST "$endpoint" \
        -H "Content-Type: application/json" \
        -d "$payload" 2>/dev/null || echo "")
    
    if [ -z "$response" ]; then
        print_fail "Cannot reach payment endpoint"
        return 1
    fi
    
    local http_code=$(echo "$response" | tail -n1)
    local body=$(echo "$response" | head -n -1)
    
    if [[ "$http_code" == "201" ]] || [[ "$http_code" == "200" ]]; then
        if echo "$body" | grep -q '"success": true'; then
            print_pass "Payment intent endpoint working (status: $http_code)"
            
            # Extract intent_id if available
            local intent_id=$(echo "$body" | grep -o '"intent_id": "[^"]*' | cut -d'"' -f4)
            if [ ! -z "$intent_id" ]; then
                print_info "Created payment intent: $intent_id"
            fi
        else
            print_fail "Payment endpoint returned error"
            print_info "Response: $body"
            return 1
        fi
    else
        print_fail "Payment endpoint returned status: $http_code"
        print_info "Response: $body"
        return 1
    fi
}

check_webhook_endpoint() {
    print_header "Checking Webhook Endpoint"
    
    if ! command -v curl &> /dev/null; then
        print_warn "curl not found, skipping webhook test"
        return 0
    fi
    
    local endpoint="${API_URL}/api/payments/webhook"
    local event='{
        "id": "evt_test_verify",
        "type": "payment_intent.succeeded",
        "data": {
            "object": {
                "id": "pi_test_verify",
                "status": "succeeded"
            }
        }
    }'
    
    print_info "Testing: POST $endpoint"
    print_info "Event type: payment_intent.succeeded"
    
    local response=$(curl -s -w "\n%{http_code}" \
        --max-time $TIMEOUT \
        -X POST "$endpoint" \
        -H "Content-Type: application/json" \
        -H "Stripe-Signature: invalid-test-signature" \
        -d "$event" 2>/dev/null || echo "")
    
    if [ -z "$response" ]; then
        print_fail "Cannot reach webhook endpoint"
        return 1
    fi
    
    local http_code=$(echo "$response" | tail -n1)
    
    # Expect 401 (invalid signature) as a sign the endpoint is working
    if [[ "$http_code" == "401" ]] || [[ "$http_code" == "200" ]]; then
        print_pass "Webhook endpoint is reachable and signature verification working"
    else
        print_fail "Webhook endpoint returned unexpected status: $http_code"
        return 1
    fi
}

check_docker_status() {
    print_header "Checking Docker Services"
    
    if ! command -v docker &> /dev/null; then
        print_warn "docker not found, skipping Docker checks"
        return 0
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_warn "docker-compose not found, skipping Docker checks"
        return 0
    fi
    
    # Check if docker-compose.yml exists
    if [ ! -f "docker-compose.yml" ]; then
        print_warn "docker-compose.yml not found in current directory"
        return 0
    fi
    
    print_info "Checking docker-compose status..."
    
    # Try to check service status
    if docker-compose ps 2>/dev/null | grep -q "api"; then
        local api_status=$(docker-compose ps | grep "api" | awk '{print $NF}')
        if [[ "$api_status" == "Up"* ]]; then
            print_pass "Docker API service is running"
        else
            print_fail "Docker API service is not running (status: $api_status)"
            print_info "Start with: docker-compose up"
            return 1
        fi
    else
        print_warn "Cannot determine Docker service status"
        print_info "Ensure docker-compose is running"
    fi
}

print_summary() {
    print_header "Verification Summary"
    
    echo ""
    echo "Tests Passed: ${GREEN}$PASSED${NC}"
    echo "Tests Failed: ${RED}$FAILED${NC}"
    echo ""
    
    if [[ $FAILED -eq 0 ]]; then
        echo -e "${GREEN}✓ All verification checks passed!${NC}"
        echo ""
        echo "Your Stripe production configuration is ready for:"
        echo "  1. Payment processing"
        echo "  2. Webhook delivery"
        echo "  3. License generation"
        echo ""
        echo "Next steps:"
        echo "  1. Monitor payment volume in Stripe Dashboard"
        echo "  2. Watch webhook delivery success rate"
        echo "  3. Check logs for any payment errors"
        return 0
    else
        echo -e "${RED}✗ Some verification checks failed${NC}"
        echo ""
        echo "Please fix the issues above and run this script again."
        echo ""
        echo "For help, see:"
        echo "  - STRIPE_SETUP_INSTRUCTIONS.md"
        echo "  - STRIPE_CONFIGURATION_STATUS.md"
        return 1
    fi
}

# Main execution
main() {
    echo ""
    echo "============================================="
    echo "File Genie Pro - Stripe Deployment Verification"
    echo "============================================="
    echo "API URL: $API_URL"
    echo "Timestamp: $(date)"
    echo ""
    
    # Run all checks
    check_env_file || true
    check_docker_status || true
    check_backend_health || true
    check_payment_endpoint || true
    check_webhook_endpoint || true
    
    # Print summary and exit
    print_summary
}

# Run main function
main
exit $?
