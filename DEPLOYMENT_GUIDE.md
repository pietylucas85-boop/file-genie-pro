# Phase 4: Deployment Guide

## 1. Landing Page Deployment (5 minutes)

### Option A: Deploy to digi-master.com (You Own This Domain)

**Assuming you have access to your hosting provider:**

```bash
# 1. SSH into your web server
ssh user@digi-master.com

# 2. Create directory structure
mkdir -p /var/www/file-genie-pro
cd /var/www/file-genie-pro

# 3. Copy landing page
scp landing_page.html user@digi-master.com:/var/www/file-genie-pro/index.html

# 4. Create subdirectories
mkdir -p downloads public/css public/js

# 5. Copy asset files (if needed)
cp landing_page.html /var/www/file-genie-pro/index.html

# 6. Set permissions
chmod -R 755 /var/www/file-genie-pro
chown -R www-data:www-data /var/www/file-genie-pro

# 7. Configure nginx/apache
# For nginx: add this to your server block
location /file-genie-pro {
    root /var/www;
    try_files $uri $uri/ index.html;
    expires 1h;
    add_header Cache-Control "public, max-age=3600";
}

# 8. Reload web server
sudo systemctl reload nginx
# or
sudo systemctl reload apache2

# 9. Test
curl https://digi-master.com/file-genie-pro
```

**Verify:**
```
✅ https://digi-master.com/file-genie-pro loads without errors
✅ CSS/colors display correctly
✅ All links are functional
✅ Download buttons ready (we'll add actual links next)
```

---

### Option B: Use AWS S3 + CloudFront (CDN)

```bash
# 1. Create S3 bucket
aws s3 mb s3://file-genie-pro --region us-east-1

# 2. Upload landing page
aws s3 cp landing_page.html s3://file-genie-pro/index.html \
  --content-type "text/html; charset=utf-8" \
  --acl public-read \
  --metadata "Cache-Control=max-age=3600"

# 3. Enable static website hosting
aws s3api put-bucket-website \
  --bucket file-genie-pro \
  --website-configuration '{"IndexDocument": {"Suffix": "index.html"}}'

# 4. Create CloudFront distribution
# (Use AWS Console or AWS CLI)

# 5. Point digi-master.com DNS to CloudFront
# In your DNS provider, create CNAME:
# file-genie-pro.digi-master.com → d123456.cloudfront.net

# 6. Create SSL certificate
# Use AWS Certificate Manager (free)

# 7. Test
curl https://file-genie-pro.digi-master.com
```

---

## 2. Download Page Setup

### Create `/downloads` directory

```bash
# Create downloads page that shows available versions
cat > /var/www/file-genie-pro/downloads.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
    <title>Download File Genie Pro</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI'; padding: 40px; }
        .download-card { border: 2px solid #667eea; padding: 20px; margin: 20px 0; border-radius: 8px; }
        .btn { padding: 12px 30px; background: #667eea; color: white; border: none; border-radius: 6px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>Download File Genie Pro</h1>
    
    <div class="download-card">
        <h2>Windows 10/11 Installer (Recommended)</h2>
        <p>Full installation wizard. 75 MB.</p>
        <a href="/downloads/file-genie-pro-installer.exe" class="btn">Download Installer</a>
    </div>

    <div class="download-card">
        <h2>Portable Version (No Installation)</h2>
        <p>Run directly from USB or any folder. 75 MB.</p>
        <a href="/downloads/file-genie-pro-portable.exe" class="btn">Download Portable</a>
    </div>

    <p>System requirements: Windows 10/11, 100 MB free disk space, .NET Framework 4.8+</p>
</body>
</html>
EOF
```

---

## 3. Backend/License Server Deployment

### Local Development (Testing)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -c "from src.database import init_db; init_db()"

# Start server
python -m flask --app src.api.app run --host 0.0.0.0 --port 5000

# Test
curl http://localhost:5000/api/monitoring/health
# Should return: {"status": "green"}
```

### Docker Deployment (Production)

```bash
# 1. Build image
docker build -t file-genie-pro:latest .

# 2. Set environment variables
export STRIPE_SECRET_KEY="sk_live_..."
export STRIPE_WEBHOOK_SECRET="whsec_..."
export DATABASE_URL="postgresql://user:pass@db:5432/file_genie"
export FLASK_ENV="production"
export SECRET_KEY="$(openssl rand -hex 32)"

# 3. Run with docker-compose
docker-compose up -d

# 4. Verify services
docker-compose ps
# Should show:
# - postgres running
# - redis running
# - web running
# - nginx running

# 5. Test health
curl https://localhost/api/monitoring/health

# 6. View logs
docker-compose logs -f web

# 7. Stop services
docker-compose down
```

---

### Production Deployment (DigitalOcean / AWS)

#### Option A: DigitalOcean App Platform

```bash
# 1. Connect your GitHub repo
# Go to DigitalOcean → Apps → Create App → GitHub

# 2. Add environment variables
STRIPE_SECRET_KEY=sk_live_...
DATABASE_URL=postgresql://...
FLASK_ENV=production

# 3. Set build command
docker-compose build

# 4. Set run command
docker-compose up -d

# 5. Configure domain
# Point digi-master.com DNS A record to your app IP

# 6. Enable HTTPS
# DigitalOcean automatically provisions Let's Encrypt cert

# 7. Deploy
# Push to main branch → auto-deploys
```

#### Option B: AWS EC2

```bash
# 1. Launch EC2 instance (Ubuntu 20.04)
# Instance type: t3.small (sufficient for launch)
# Storage: 20 GB SSD
# Security group: Allow 80, 443, 22

# 2. SSH into instance
ssh -i key.pem ubuntu@your-instance-ip

# 3. Install Docker
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo usermod -aG docker ubuntu

# 4. Clone repo
git clone https://github.com/yourname/file-genie-pro.git
cd file-genie-pro/backend

# 5. Create .env file
cat > .env << EOF
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
DATABASE_URL=postgresql://postgres:password@db:5432/file_genie
FLASK_ENV=production
SECRET_KEY=$(openssl rand -hex 32)
EOF

# 6. Deploy
docker-compose up -d

# 7. Configure nginx
sudo apt-get install -y nginx
# Copy nginx config from repo
sudo cp nginx.conf /etc/nginx/sites-available/default
sudo nginx -t
sudo systemctl restart nginx

# 8. Configure SSL (Let's Encrypt)
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot --nginx -d digi-master.com

# 9. Setup auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# 10. Configure firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# 11. Monitoring (Optional: CloudWatch, DataDog)
# Add monitoring agent to docker-compose.yml
```

---

## 4. Stripe Configuration

### Test Mode (Before Launch)

```bash
# 1. Get API keys from Stripe Dashboard
# https://dashboard.stripe.com/apikeys

# 2. Test payment flow
curl -X POST http://localhost:5000/api/payments/intent \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 2999,
    "currency": "usd",
    "plan": "home",
    "email": "test@example.com"
  }'

# Response should include:
# {
#   "client_secret": "pi_...",
#   "amount": 2999,
#   "status": "requires_payment_method"
# }

# 3. Test webhook signature
# Use Stripe CLI to forward webhooks
stripe listen --forward-to localhost:5000/api/payments/webhook

# 4. Trigger test event
stripe trigger payment_intent.succeeded
```

### Production Mode (Launch)

```bash
# 1. Whitelist webhook endpoints
# Go to Stripe Dashboard → Webhooks
# Add endpoint: https://digi-master.com/api/payments/webhook

# 2. Events to enable:
# - payment_intent.succeeded
# - charge.refunded
# - customer.subscription.deleted

# 3. Update production API keys
# Replace test_sk_... with live sk_...
# Replace test_rk_... with live rk_...

# 4. Update Stripe signing secret
# Get from Webhook signing secret in Dashboard

# 5. Test with real payment (use test card first)
# Test Card: 4242 4242 4242 4242
# Exp: 12/25, CVC: 123

# 6. Monitor webhook logs
# Go to Stripe Dashboard → Logs → Events
```

---

## 5. Email Configuration

### Gmail Setup (For Support Email)

```bash
# 1. Enable 2-Factor Authentication on Gmail
# Go to myaccount.google.com → Security

# 2. Create App Password
# Go to myaccount.google.com → App Passwords
# Select: Mail, Windows Computer
# Copy 16-character password

# 3. Configure .env
cat >> .env << EOF
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=support@digi-master.com  # Your Gmail
SMTP_PASSWORD=xxxxxxxxxxxxxxxx     # 16-char app password
MAIL_FROM_NAME=File Genie Pro Support
EOF

# 4. Test email
python -c "
from src.email_service import send_email
send_email(
    to='test@example.com',
    subject='Test',
    body='This is a test email'
)
"

# Response: Email sent successfully
```

### Alternative: SendGrid

```bash
# 1. Sign up for SendGrid (free tier: 100/day)
# https://sendgrid.com

# 2. Get API key
# Go to Settings → API Keys → Create API Key

# 3. Configure .env
cat >> .env << EOF
SENDGRID_API_KEY=SG.xxxxxxxxxxxxx
MAIL_FROM=support@digi-master.com
EOF

# 4. Test
python -c "
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

message = Mail(
    from_email='support@digi-master.com',
    to_emails='test@example.com',
    subject='Test Email',
    plain_text_content='This is a test.'
)

try:
    sg = SendGridAPIClient(api_key)
    response = sg.send(message)
    print('Email sent:', response.status_code)
except Exception as e:
    print('Error:', e)
"
```

---

## 6. DNS Configuration

### Update DNS Records

```bash
# 1. Point main domain to landing page
# In your DNS provider (GoDaddy, Namecheap, etc.):

A record:
  Type: A
  Name: file-genie-pro
  Value: [Your web server IP]
  TTL: 3600

# OR for CloudFront:
CNAME record:
  Type: CNAME
  Name: file-genie-pro
  Value: d123456.cloudfront.net
  TTL: 3600

# 2. Point backend to API server
A record:
  Type: A
  Name: api.file-genie-pro
  Value: [Your backend server IP]
  TTL: 3600

# 3. Email configuration
MX record:
  Type: MX
  Name: digi-master.com
  Value: aspmx.l.google.com (or SendGrid equivalent)
  Priority: 10
  TTL: 3600

# 4. Verify with dig
dig file-genie-pro.digi-master.com
dig api.file-genie-pro.digi-master.com
```

---

## 7. Pre-Launch Testing Checklist

```bash
# Landing Page
curl https://digi-master.com/file-genie-pro
# Status: 200 OK ✓

# License Server
curl https://api.file-genie-pro/api/monitoring/health
# Response: {"status": "green"} ✓

# Database
psql postgresql://user:pass@localhost/file_genie -c "SELECT COUNT(*) FROM licenses;"
# Response: 0 ✓

# Stripe
curl -X POST https://api.file-genie-pro/api/payments/intent \
  -H "Content-Type: application/json" \
  -d '{"amount": 2999, "currency": "usd"}'
# Response: 200 with client_secret ✓

# Email
python -c "from src.email_service import send_test_email; send_test_email('test@example.com')"
# Check inbox ✓

# SSL Certificate
openssl s_client -connect file-genie-pro.digi-master.com:443
# Shows valid cert from Let's Encrypt ✓

# Monitoring Dashboard
curl https://monitoring.digi-master.com/health
# Status: 200 ✓
```

---

## 8. Rollback Plan

### If Critical Error on Launch Day

```bash
# 1. Immediate: Stop accepting new payments
docker-compose pause web  # Pause Flask app

# 2. Notify users
# Post status update: "Temporary maintenance, back in 15 min"

# 3. Investigate logs
docker-compose logs -f web | grep ERROR

# 4. Option A: Restart services
docker-compose restart web postgres redis

# 5. Option B: Rollback code
git revert [commit-hash]
git push
docker-compose build && docker-compose up -d

# 6. Option C: Use previous version
docker-compose down
docker run -d --name file-genie-pro:v1.0 [previous-image]

# 7. Verify health
curl https://api.file-genie-pro/api/monitoring/health

# 8. Resume operations
docker-compose unpause web

# 9. Monitor intensely for 1 hour
watch -n 5 'curl https://api.file-genie-pro/api/monitoring/metrics | jq .'
```

---

## Final Verification

Before launching, ensure:

```bash
# All environment variables set
env | grep -E "STRIPE|DATABASE|FLASK|SECRET"

# All services running
docker-compose ps | grep -E "postgres|redis|web|nginx"

# Health checks passing
curl -s https://digi-master.com/file-genie-pro | grep -q "File Genie Pro" && echo "✅ Landing page"
curl -s https://api.file-genie-pro/api/monitoring/health | jq . && echo "✅ API health"

# Database responding
psql $DATABASE_URL -c "\dt" && echo "✅ Database"

# Email working
python scripts/test_email.py && echo "✅ Email"

# Stripe keys configured
python -c "import os; print(os.getenv('STRIPE_SECRET_KEY'))" | grep -q "sk_live" && echo "✅ Stripe"
```

**If all checks pass → Ready to launch! 🚀**
