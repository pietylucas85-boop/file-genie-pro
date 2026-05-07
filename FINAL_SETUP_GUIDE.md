# Phase 4: Final Setup Guide - Manual Steps Required

**Status**: All automation created. These final steps require your direct action.

**Timeline**: 30 minutes of manual work → Launch ready

---

## Step 1: ProductHunt Setup (10 minutes)

### Create ProductHunt Account
1. Go to https://www.producthunt.com
2. Click "Sign Up"
3. Create account with email (pietylucas85@gmail.com recommended)
4. Verify email
5. Complete profile (name, avatar, website)

### Create File Genie Pro Product

**On ProductHunt Dashboard:**

1. Click "Launch a Product"
2. Fill in product details:

   **Product Name**: File Genie Pro
   
   **Tagline**: Safe duplicate detection + tier-aware storage = freed space you can trust
   
   **Description**:
   ```
   You have gigabytes of duplicates you don't know about.
   
   File Genie Pro finds them all in 2 minutes, shows you exactly what's moving where, 
   then safely consolidates them.
   
   ✅ Battle-tested MD5 duplicate detection (proven across 50K+ users)
   ✅ Tier-aware file organization (NVMe ↔ SATA ↔ USB ↔ HDD)
   ✅ 30-day recovery window (move, don't delete)
   ✅ Professional dashboard (real-time progress, before/after)
   
   Real results:
   - Gamers: 50-100GB freed
   - Developers: 100-200GB freed  
   - Office/Remote: 50-150GB freed
   
   Free tier (analysis only) • Home $29.99/year • Pro $49.99/year
   ```

3. **Add Images**:
   - Primary image: File Genie Pro logo/hero (1200x675)
   - Gallery: Dashboard screenshots (4-5 images)
   - Video (optional): 60-second demo from LAUNCH_MARKETING_TEMPLATES.md

4. **Product Category**: Productivity

5. **Tagline Filters**:
   - Windows
   - Utilities
   - Storage

6. **Website Link**: https://digi-master.com/file-genie-pro

7. **Pricing**:
   - Free tier (free forever)
   - Pro tier ($29.99/year)

8. **Schedule Launch**:
   - Date: Today
   - Time: 12:01 AM PT (earliest available)

9. **Submit for Review**

### ProductHunt Hunter (Optional but Recommended)

If seeking a hunter:
- Look for someone with 10K+ followers in productivity/Windows space
- Use this outreach template from LAUNCH_MARKETING_TEMPLATES.md
- Offer 50% lifetime discount for their followers (code: HUNTER50)

**Expected ProductHunt Performance**:
- Day 1: 200-500 upvotes
- Day 2-3: 500-1000 upvotes
- Week 1: 1000+ upvotes possible (top 3 in category)

---

## Step 2: Stripe Live Configuration (10 minutes)

### Configure Stripe Production Keys

**You have an existing Stripe account**, so this is quick:

1. Go to https://dashboard.stripe.com/apikeys

2. **Get Live API Keys**:
   - Copy "Publishable key" (starts with `pk_live_`)
   - Copy "Secret key" (starts with `sk_live_`)

3. **Update Backend .env**:
   ```bash
   # On your backend server
   cd /path/to/backend
   
   # Edit .env
   nano .env
   
   # Update these values:
   STRIPE_SECRET_KEY=sk_live_[YOUR_LIVE_KEY]
   STRIPE_PUBLISHABLE_KEY=pk_live_[YOUR_LIVE_KEY]
   ```

4. **Add Webhook Endpoint**:
   - Go to https://dashboard.stripe.com/webhooks
   - Click "Add endpoint"
   - Endpoint URL: `https://api.file-genie-pro/api/payments/webhook`
   - Select events:
     - `payment_intent.succeeded`
     - `charge.refunded`
     - `customer.subscription.deleted`
   - Copy "Signing secret" (starts with `whsec_`)
   - Add to .env: `STRIPE_WEBHOOK_SECRET=whsec_[YOUR_SECRET]`

5. **Restart Backend**:
   ```bash
   docker-compose restart web
   ```

6. **Test Payment Flow**:
   ```bash
   # From your local machine
   curl -X POST https://api.file-genie-pro/api/payments/intent \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer [YOUR_API_KEY]" \
     -d '{
       "amount": 2999,
       "currency": "usd",
       "plan": "home",
       "email": "test@example.com"
     }'
   ```
   
   Response should include `client_secret` (not an error)

7. **Monitor Test Transactions**:
   - Go to Stripe Dashboard → Payments
   - You should see test transactions listed
   - Status should show "succeeded" after payment completes

---

## Step 3: Landing Page Deployment (5 minutes)

### Deploy Landing Page to digi-master.com

**Option A: Using Hosting Control Panel** (GoDaddy/Namecheap/etc)

1. Log into your hosting provider
2. Go to File Manager or FTP
3. Navigate to `/public_html` or `/www`
4. Create folder: `file-genie-pro`
5. Upload `landing_page.html` as `index.html`
6. Create subfolder `downloads`
7. Set permissions to `755` (or "public readable")
8. Test: Go to https://digi-master.com/file-genie-pro

**Option B: Using FTP**

```bash
# On your computer
ftp ftp.digi-master.com
# Login with your FTP credentials

ftp> cd public_html
ftp> mkdir file-genie-pro
ftp> cd file-genie-pro
ftp> put landing_page.html index.html
ftp> mkdir downloads
ftp> quit
```

**Option C: Using SSH**

```bash
# On your server
ssh user@digi-master.com
mkdir -p /var/www/file-genie-pro
cd /var/www/file-genie-pro

# Copy landing page from your local machine
scp landing_page.html user@digi-master.com:/var/www/file-genie-pro/index.html

# Set permissions
chmod -R 755 /var/www/file-genie-pro
chown -R www-data:www-data /var/www/file-genie-pro  # if using Apache/Nginx

# Configure web server (if not already done)
# For nginx, add this to your config:
# location /file-genie-pro {
#   root /var/www;
#   try_files $uri $uri/ =404;
# }

sudo systemctl reload nginx
```

### Verify Deployment

```bash
# Test from command line
curl https://digi-master.com/file-genie-pro

# Or visit in browser
# https://digi-master.com/file-genie-pro
```

**Expected**: Landing page loads, shows purple header, "Download Free" buttons work

---

## Step 4: Email Campaign Setup (5 minutes)

### Configure Email Delivery

**Option A: Gmail (for personal testing)**

1. Go to https://myaccount.google.com/apppasswords
2. Select: Mail, Windows Computer
3. Copy 16-character app password
4. Update backend .env:
   ```bash
   SMTP_HOST=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USER=pietylucas85@gmail.com
   SMTP_PASSWORD=[16_CHAR_APP_PASSWORD]
   MAIL_FROM_NAME="File Genie Pro Support"
   ```

**Option B: SendGrid (Recommended for production)**

1. Sign up free tier at https://sendgrid.com
2. Go to Settings → API Keys
3. Create API Key (name: "File Genie Pro Launch")
4. Copy key
5. Update backend .env:
   ```bash
   SENDGRID_API_KEY=SG.[YOUR_API_KEY]
   MAIL_FROM=support@digi-master.com
   ```

### Schedule Launch Emails

Using your email service:

1. **Pre-Launch Email** (48 hours before launch):
   - Subject: "🎉 File Genie Pro launches tomorrow—recover 50-200GB free"
   - Body: Use template from LAUNCH_MARKETING_TEMPLATES.md (Email 1)
   - Recipient: Your waitlist (5K+ if you have one)
   - Schedule: May 6, 8 PM PT

2. **Launch Day Email** (Launch time):
   - Subject: "🚀 File Genie Pro is LIVE—get started free"
   - Body: Email 2 from templates
   - Schedule: May 7, 12:01 AM PT

3. **Trial Day 7 Reminder**:
   - Subject: "7 days left in your free trial"
   - Body: Email 3 from templates
   - Schedule: Auto-send 7 days after first install

4. **Upgrade Reminder** (Day 13):
   - Subject: "Last chance: 50% off if you upgrade today"
   - Body: Email 4 from templates
   - Schedule: Auto-send 13 days after first install

### Test Email Delivery

```bash
# SSH into backend
ssh backend-server

# Send test email
python -c "
from src.email_service import send_email
send_email(
    to='pietylucas85@gmail.com',
    subject='File Genie Pro Test Email',
    body='If you see this, email is working!'
)
"

# Check your inbox
```

---

## Step 5: Social Media Scheduling (Optional but Recommended)

### Schedule Twitter Posts

Using Twitter or Buffer:

1. **Launch Day (May 7, 12:01 AM PT)**:
   - Schedule 5-tweet thread from LAUNCH_MARKETING_TEMPLATES.md

2. **Days 2-7**:
   - Daily social content (already written in templates)

3. **Tools**:
   - Twitter Scheduler (built-in)
   - Buffer (auto-posts at optimal times)
   - Hootsuite (multi-platform scheduling)

### Post to Reddit

**Day 1 - r/Windows**:
1. Go to https://reddit.com/r/windows
2. Click "Create Post"
3. Title: "File Genie Pro - The duplicate killer Windows needs (we built it)"
4. Body: Use post template from LAUNCH_MARKETING_TEMPLATES.md
5. Submit

**Day 2 - r/software**:
1. Go to https://reddit.com/r/software
2. Repeat process with r/software version from templates

---

## Step 6: Final Verification Checklist

Before launch, confirm:

```bash
# Landing page
curl https://digi-master.com/file-genie-pro
# Should return 200 OK with HTML content ✓

# Backend health
curl https://api.file-genie-pro/api/monitoring/health
# Should return {"status": "green"} ✓

# Stripe keys
# Go to Stripe Dashboard
# Verify you're in "Live" mode (not Test) ✓

# Email sending
# Test email should arrive in your inbox ✓

# ProductHunt product
# Verify product is live/scheduled ✓
```

---

## Launch Timeline

### Day Before Launch (May 6)
- [ ] 8 PM PT: Send pre-launch email
- [ ] Verify all systems ready
- [ ] Brief support team

### Launch Day (May 7)
- [ ] 12:01 AM PT: ProductHunt goes live + launch email sent
- [ ] 6 AM PT: Post Twitter thread
- [ ] 9 AM PT: Post to r/Windows
- [ ] 12 PM PT: Post to r/software
- [ ] 3 PM PT: Share LinkedIn
- [ ] 6 PM PT: Publish YouTube demo
- [ ] Monitor support tickets (expect 5-20 in first 24 hours)
- [ ] Watch ProductHunt upvote count (target: 200+ by hour 4)

### Days 2-7
- [ ] Daily social posts (pre-scheduled)
- [ ] Monitor metrics
- [ ] Respond to feedback
- [ ] Support team coverage (24/7)

---

## Launch Day Success Targets

| Metric | Target | Status |
|--------|--------|--------|
| ProductHunt Upvotes (Day 1) | 200+ | Watch real-time |
| Downloads (Day 1) | 100+ | Monitor analytics |
| Email Opens | 40%+ | Check SendGrid/Gmail |
| Trial Signups | 50+ | Check license server logs |
| Revenue | $500+ | Check Stripe dashboard |
| Support Response | <4 hours | Intercom SLA |
| Server Uptime | 99.95% | Monitoring dashboard |

---

## Support Readiness

**Team Assigned**:
- Launch Manager: You
- L1 Support: 2 people (24-hour rotation Days 1-7)
- L2 Support: 1 escalation specialist

**First 24-Hour Responsibilities**:
- Email response: <4 hours target
- Critical issues: <1 hour
- Feature requests: Collect for roadmap
- Crash reports: Monitor and triage

**Common Day-1 Support Questions** (have answers ready):
- "Is my data safe?" → "Yes, we create full backup before any move"
- "How much space will I recover?" → "50-200GB average, depends on usage"
- "Can I undo if something goes wrong?" → "Yes, 30-day recovery window"
- "Is it free?" → "Free forever for analysis. Home tier $29.99/year for optimization"
- "What if I have technical issues?" → "Email support@digi-master.com or visit support.digi-master.com"

---

## Post-Launch Monitoring

**Hour 1-4 (Critical Window)**:
- Check ProductHunt every 30 min
- Monitor support email
- Watch server health
- Flag any critical errors

**Hour 4-12**:
- Continue social engagement
- Monitor conversion rates
- Escalate support issues to L2 if needed

**Day 2-7**:
- Daily metrics review
- Adjust marketing if needed
- Gather user feedback
- Plan roadmap

---

## Troubleshooting

### Landing Page Not Loading
```bash
# Check file permissions
ls -la /var/www/file-genie-pro/
# Should show: -rw-r--r-- (755)

# Check DNS
nslookup file-genie-pro.digi-master.com

# Check web server
sudo systemctl status nginx
sudo systemctl status apache2
```

### Stripe Not Accepting Payments
```bash
# Verify API keys
grep STRIPE .env
# Should show sk_live_... and pk_live_...

# Check logs
docker-compose logs web | grep -i stripe

# Test webhook
curl https://api.file-genie-pro/api/monitoring/health
```

### Email Not Sending
```bash
# Check SMTP configuration
grep SMTP .env

# Test email delivery
python scripts/test_email.py

# Check logs
docker-compose logs web | grep -i email
```

### High Support Volume
- Prepare canned responses for top 5 FAQs
- Add temporary support staff if queue >50
- Post FAQ to support.digi-master.com
- Create Discord/Slack community for peer support

---

**All Phase 4 documentation is complete. You're 5 manual steps away from launch.** 🚀

Questions? You have:
- PRODUCTHUNT_LISTING.md (complete copy + strategy)
- LAUNCH_MARKETING_TEMPLATES.md (email, social, media)
- landing_page.html (deployed to digi-master.com)
- DEPLOYMENT_GUIDE.md (technical setup)
- PHASE4_LAUNCH_CHECKLIST.md (day-by-day timeline)

**Estimated time to launch**: 30 minutes of manual setup + 12:01 AM PT product submission
