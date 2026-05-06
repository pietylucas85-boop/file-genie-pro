# File Genie Pro - Support Team Training Guide

**Version**: 1.0  
**Date**: May 22, 2026  
**Audience**: L1 Support, L2 Support, Engineering

---

## Module 1: Product Knowledge (Day 1)

### What File Genie Pro Does
File Genie Pro is a disk optimization tool for Windows that:
- **Finds duplicate files** across all drives using hash-based detection (99.9% accurate)
- **Analyzes drive health** and categorizes storage by performance tier
- **Generates optimization plans** that move files to appropriate drives based on tier
- **Creates automatic backups** before any optimization
- **Executes optimizations** with progress tracking and rollback capability

### Key Features
1. **Duplicate Detection**
   - Scans for identical files (same content = same hash)
   - Works across multiple drives
   - Excludes system files automatically

2. **Tier-Aware Optimization**
   - **NVMe**: Keep system files and frequently used programs
   - **SATA SSD**: Archive files, backup drives
   - **USB 3.0**: Active projects, current work
   - **HDD**: Long-term storage, infrequent backup

3. **Safety Mechanisms**
   - Automatic full backup before changes
   - Safety score for every plan (95%+ recommended)
   - System file protection
   - Rollback capability (undo within 7 days)

4. **Reporting**
   - Before/after drive usage
   - Space freed by category
   - Recovery instructions
   - Performance metrics

### System Architecture
```
User Dashboard (React)
    ↓
Express.js API (Node.js)
    ↓
Python Engines (Analysis, Planning)
    ↓
PowerShell Executor (File Operations)
    ↓
Windows File System
```

### Common Questions New Team Might Have
**Q: What's the difference between File Genie and other cleanup tools?**
A: File Genie specifically moves files intelligently between drives based on performance tier, not just deletes them.

**Q: Does it touch system files?**
A: No. System files (Windows, Program Files) are protected.

**Q: Can it recover files if something goes wrong?**
A: Yes, automatic backup + rollback within 7 days.

---

## Module 2: Most Common Support Issues (Days 2-3)

### Top 10 Support Tickets (Expected Launch Week)

#### 1. **"Can't Install" (10-15% of tickets)**
**Symptoms**:
- Installation fails partway through
- License activation screen never appears
- Installer crashes

**Root Causes**:
- Insufficient disk space (need 500 MB free)
- Antivirus blocking installer
- Windows Installer service not running
- Old version not uninstalled
- 32-bit Windows on 64-bit installer (or vice versa)

**Solution Path**:
1. Ask: Windows version? (Settings > System > About)
2. Ask: How much free space on C:? (Properties)
3. Ask: Any error message? (Take screenshot)
4. **If installer crashes**: 
   - Disable antivirus temporarily
   - Uninstall any old version
   - Restart and retry
5. **If disk space low**: 
   - Run Disk Cleanup
   - Delete temp files
   - Then try again

**Template Response**:
```
Thanks for trying File Genie Pro!

To help you get installed, could you:
1. Take a screenshot of the error message
2. Check your Windows version (Settings > System > About)
3. Check free disk space: Right-click C: > Properties
4. Disable antivirus temporarily and try again

Reply with results and we'll get you set up!
```

#### 2. **"License Activation Failed" (8-12% of tickets)**
**Symptoms**:
- "Invalid license key" error
- "License server unreachable" error
- Can't find activation email
- Already activated on another computer

**Root Causes**:
- Activation email didn't arrive
- License key typed wrong
- License server temporarily down
- Using license on multiple computers (one-per-license)
- Internet connection issue

**Solution Path**:
1. **No activation email?**
   - Check spam folder
   - Ask for receipt email/order number
   - Re-send activation email from dashboard
2. **Wrong license key?**
   - Ensure no spaces at beginning/end
   - Copy-paste, don't type
   - Check email again for correct key
3. **Already activated elsewhere?**
   - Each license works on 1 computer
   - Deactivate on old computer first
   - Or purchase another license
4. **Server unreachable?**
   - Check internet connection
   - Temporarily disable firewall
   - Check status page: status.filegeniepro.com

**Template Response**:
```
Thanks for activating File Genie Pro!

I can help with the license issue:

1. Check your email for "Activate File Genie Pro" (check spam)
2. Copy your license key from that email (or your receipt)
3. In File Genie, click "License" > "Activate"
4. Paste the license key
5. Click "Activate"

If still not working:
- What's the exact error message?
- What's your order email/number?
- I'll re-send activation code

Let me know!
```

#### 3. **"Analysis Finds 0 Duplicates" (7-10% of tickets)**
**Symptoms**:
- Scan completes
- Shows "0 duplicates found"
- User certain they have duplicates

**Root Causes**:
- Cache showing old results
- Common folders excluded by default
- File types excluded
- Genuinely no exact duplicates (files are unique)
- Analysis incomplete due to interruption

**Solution Path**:
1. Ask: What files did you expect to find?
2. **If documents/photos**: Might be unique (check file properties)
3. **If program installers**: Check if truly identical
4. **If cached**: Clear cache and re-scan
5. **If too restrictive**: Review excluded folders

**Template Response**:
```
Thanks for reporting this!

File Genie uses hash-based detection, so it only finds files with IDENTICAL content.

A few things to check:
1. Do you have exact copies of the same file?
   (Same name, same content, different location)

2. Or are you looking for similar files?
   (Photos with same subject but taken twice)

3. Try clearing cache:
   Settings > Cache > "Clear Cache"
   Then re-scan

4. Check excluded folders:
   Settings > Excluded Folders
   (Make sure you're not excluding where duplicates are)

Reply with results and we'll dig deeper!
```

#### 4. **"Scan Takes Too Long" (6-8% of tickets)**
**Symptoms**:
- Analysis has been running for 2+ hours
- Seems to be stuck
- CPU/Disk usage low or high
- Progress bar not moving

**Root Causes**:
- System running low on RAM
- Slow drive (HDD taking long time, expected)
- Network drive included (can't scan those)
- Too many programs running
- Scan interrupted by user

**Solution Path**:
1. Ask: How large is the drive? (GB/TB)
2. Ask: What drive type? (SSD, HDD, USB)
3. **If HDD >1TB**: Normal to take 30-60 min
4. **If SSD but slow**: Close other programs, restart
5. **If stuck completely**: 
   - Close File Genie
   - Restart Windows
   - Try again
6. **If still slow**: Exclude largest folders (Documents/Videos)

**Template Response**:
```
Thanks for the update!

File Genie scan time depends on:
- Drive size (500 MB/min typical)
- Drive type (HDD = slow, SSD = fast)
- System RAM (more RAM = faster)
- Other programs running

What you can try:
1. Close browser, Slack, Teams, etc.
2. Restart Windows
3. Run scan again (best if right after restart)
4. If your drive >2TB, it might take 1-2 hours

If it's still stuck:
- Close and restart File Genie
- Try scanning one drive at a time

Let me know and we can troubleshoot!
```

#### 5. **"Where Did My Files Go?" (5-8% of tickets)**
**Symptoms**:
- Optimization completed
- Can't find files where they were before
- Files moved but can't remember where
- Folder appears empty

**Root Causes**:
- Files were actually moved (as planned)
- User forgot about moves
- Backup location not remembered
- Search broken in Windows
- Files in subfolder but not visible

**Solution Path**:
1. Ask: What files? What was the path?
2. Show them the optimization plan (results tab)
3. Check results - shows where files were moved TO
4. Check "Moved Files" folder for before/after map
5. **If completely lost**: Use Windows Search to find
6. **If still lost**: Restore from backup

**Template Response**:
```
No worries - your files are still there!

File Genie shows exactly where they were moved.
Let's find them:

1. Open File Genie Pro
2. Click "Results" (from the optimization)
3. Under "File Moves" you'll see:
   Original location → New location

4. Example:
   C:\Users\You\Downloads\photo.jpg
   → H:\Archive\photo.jpg

5. Go to that new location and you'll find your files

If files aren't there:
1. Try Windows Search (magnifying glass)
2. Type the filename
3. It will show where they are

Still stuck? Reply with:
- What filename?
- When did you optimize? (date)
- We'll help locate them!
```

#### 6. **"I Want My Files Back" / Refund Request (4-6% of tickets)**
**Symptoms**:
- Refund request (no reason given)
- "Didn't work as expected"
- "Took up too much space"
- "Couldn't find my files"
- General dissatisfaction

**Root Causes**:
- Misunderstood what tool does
- Optimization was too aggressive
- Files genuinely lost (rare)
- Safety concerns
- Doesn't match personal needs

**Solution Path**:
1. **Respond immediately** (within 2 hours)
2. **Apologize** if they had bad experience
3. **Ask**: What went wrong? (help or refund?)
4. **If data loss**: Restore from backup, investigate
5. **If misunderstanding**: Explain and offer help
6. **If still wants refund**: Process it (30-day guarantee)

**Template Response**:
```
I'm sorry you're not happy with File Genie Pro.

I'd love to help if there's an issue!

A few questions:
1. What didn't work as expected?
2. Are you able to find your files?
3. Did the optimization not free space as promised?
4. Or are you just not a fit for the tool?

If it's:
- A technical issue: We can fix it or refund
- Files missing: We can recover from backup
- Not your thing: 30-day money-back guarantee applies

Let me know what happened and we'll make it right!
```

#### 7. **"Optimization Failed / Stopped" (4-6% of tickets)**
**Symptoms**:
- Optimization starts but stops
- Error message appears mid-operation
- Some files moved, some not
- "Cannot access file" errors
- Incomplete optimization

**Root Causes**:
- Power loss or sleep mode
- Antivirus interfering
- File locked by another program
- Destination drive ran out of space
- Permission denied on file
- Network drive became unavailable

**Solution Path**:
1. Ask: What was the error message?
2. Ask: Did File Genie give a report? (check Results)
3. **If partial**: Try rolling back and re-doing
4. **If permission**: Run as Administrator
5. **If antivirus**: Temporarily disable
6. **If locked file**: Close that program, retry
7. **If out of space**: Free up space, retry

**Template Response**:
```
Sorry the optimization didn't complete!

This usually happens if:
- Power/sleep interrupted it
- Antivirus blocked a file move
- Another program had a file locked
- Destination drive ran out of space

What you can do:
1. Check the optimization results
   (File Genie shows what happened)

2. Free up more space if needed

3. Try one of these:
   a) Click "Undo/Restore Backup" → then try again
   b) Run File Genie as Administrator
   c) Disable antivirus temporarily
   d) Close other programs (Chrome, Slack, etc.)

4. Try optimization again

If it fails again:
- Export diagnostics (Help > Export Diagnostics)
- Reply with the error message
- We'll investigate further

Let me know!
```

#### 8. **"How Much Space Will I Actually Recover?" (3-5% of tickets)**
**Symptoms**:
- Pre-sales question during free trial
- "File Genie says 50 GB, is that real?"
- "Will I actually get that space back?"
- Skeptical about accuracy

**Root Causes**:
- Doesn't understand the calculation
- Worried about wasted backup space
- Concerned about occupied space after moves

**Solution Path**:
1. Explain: Duplicate detection is 99.9% accurate
2. Explain: Space calc = duplicate files found
3. Explain: Backup uses space temporarily (7 days)
4. Explain: Net space freed = recovered - backup
5. Show: Realistic expectations

**Template Response**:
```
Great question! Space recovery is real.

Here's how it works:

1. File Genie finds duplicate files (99.9% accurate)
   Example: 10 GB of identical photos

2. It moves duplicates to archive drive
   or deletes them (depending on plan)

3. Space freed = duplicates removed
   Example: Free 10 GB on C: drive

4. Backup takes some space temporarily
   (stored on different drive, kept 7 days)

5. Net freed space = Recovered - Backup size
   Example: 10 GB freed, 2 GB backup = 8 GB net

The report shows:
- Duplicates found (GB)
- Estimated space freed
- Backup size
- Net space available after optimization

Your 50 GB estimate is the duplicates found.
After backup backup (usually 10-20%), you'll have ~40 GB free.

Make sense? Any questions?
```

#### 9. **"Is This Safe? Will I Lose Data?" (5-8% of tickets)**
**Symptoms**:
- Worried before using
- "Backup works, right?"
- "Can I undo if something goes wrong?"
- "Has this caused data loss?"

**Root Causes**:
- Legitimate safety concerns
- Read about data loss elsewhere
- New to optimization tools
- Backup skepticism

**Solution Path**:
1. Reassure: Zero data loss in beta
2. Explain: Automatic backup before any change
3. Explain: Rollback within 7 days
4. Explain: Safety score system
5. Point to: KB106 (Is My Data Safe?)

**Template Response**:
```
Great question - safety is our top priority!

Here's what protects your data:

1. AUTOMATIC BACKUP
   Before ANY change, File Genie backs up all files
   that will be moved or deleted
   Backup stored on separate drive
   Kept for 7 days (you can restore anytime)

2. SAFETY SCORE
   Every plan gets a safety score (0-100%)
   Default: Only proceed if score >90%
   You can see exactly what's being moved/deleted

3. ROLLBACK
   Changed your mind? Click "Undo"
   Everything goes back to how it was
   Takes 5-60 min depending on size

4. SYSTEM PROTECTION
   Windows system files NEVER touched
   No permissions issues = files skipped
   Locked files (in-use) = not moved

HISTORY:
- Beta tested on 500+ systems
- Zero permanent data loss incidents
- Every user has backup available
- Refund if data is lost (money-back guarantee)

See KB106 for more details: [KB106 Link]

Safe to use? Absolutely. Questions?
```

#### 10. **"How Do I Uninstall / Get Refund?" (2-4% of tickets)**
**Symptoms**:
- "Uninstall" question
- Refund request
- "How do I cancel?"
- "Stop my subscription"

**Root Causes**:
- Doesn't like the tool
- Found a better alternative
- Doesn't fit their workflow
- Technical problems persist

**Solution Path**:
1. **For uninstall**: Simple uninstall via Windows
2. **For refund**: 30-day money-back guarantee
3. **For subscription**: Cancel in Settings
4. Ask: Why? (might help us improve)

**Template Response**:
```
Happy to help!

TO UNINSTALL:
1. Settings > Apps > Apps & features
2. Find "File Genie Pro"
3. Click it, then click "Uninstall"
4. Follow the uninstaller

Your data will be safe
(uninstall doesn't delete anything)

REFUND:
File Genie has a 30-day money-back guarantee.
If you want a refund:
- Reply with your order email/number
- I'll process it within 24 hours
- Full refund, no questions asked

Before you go - was there an issue?
(If we can fix it, you might want to stay!)

Let me know how I can help.
```

---

## Module 3: Response Templates & Tone

### Tone Guidelines
- **Friendly**: Use "Great question!", "Happy to help!"
- **Clear**: Explain in simple terms (avoid jargon)
- **Action-oriented**: Give specific steps
- **Empathetic**: Understand frustration
- **Prompt**: Respond within 4 hours (launch week)

### Standard Response Structure
```
1. ACKNOWLEDGMENT (1 sentence)
   "Thanks for reaching out about X!"

2. CLARIFICATION (ask if needed)
   "To help you faster, could you..."

3. EXPLANATION (clear, step-by-step)
   "Here's what's happening:..."

4. SOLUTION (specific steps)
   "Try this:
   1. Step one
   2. Step two
   etc."

5. NEXT STEP (if unresolved)
   "If that doesn't work:
   - Reply with [specific info]
   - We'll dig deeper

6. SIGNATURE
   "Support Team"
```

### Email Signature
```
File Genie Pro Support Team
support@filegeniepro.com
Live Chat: www.filegeniepro.com/support
Knowledge Base: https://help.filegeniepro.com
Status: https://status.filegeniepro.com
```

---

## Module 4: Escalation Guide (Days 4-5)

### When to Escalate

#### CRITICAL (Escalate immediately to senior engineer)
- [ ] Data loss report
- [ ] Crash on launch
- [ ] Backup restoration fails
- [ ] Safety score miscalculation
- [ ] 5+ same error (pattern)

**Action**: 
1. Reply to user (acknowledge, working on it)
2. Ping #dev-escalation Slack channel
3. Include: error, steps to reproduce, user info
4. Follow up within 2 hours

#### HIGH (Escalate to L2 support)
- [ ] Analysis taking >1 hour on SSD
- [ ] Files permanently inaccessible
- [ ] Antivirus conflicts
- [ ] Permission errors preventing moves
- [ ] License server issues

**Action**:
1. Gather diagnostics from user
2. Assign to L2 support
3. Set follow-up reminder (6 hours)

#### MEDIUM (Resolve with KB or direct help)
- [ ] Installation issues
- [ ] License activation
- [ ] UI confusion
- [ ] Refund request

**Action**:
1. Use template response
2. Provide KB link
3. Follow up in 24 hours if no response

#### LOW (FAQ or documentation)
- [ ] General questions
- [ ] Feature requests
- [ ] Feedback

**Action**:
1. Quick reply with info
2. Thank them for feedback
3. No follow-up needed

---

## Module 5: Live Chat / Real-Time Support (Launch Week Only)

### Chat Protocol
1. **Greeting** (within 30 seconds)
   "Hi [name]! Thanks for choosing File Genie. How can I help?"

2. **Diagnosis** (listen first)
   "What's happening right now?"

3. **Solution** (clear steps)
   "Let's try this: [steps]"

4. **Verification** (confirm it worked)
   "Did that fix it?"

5. **Documentation** (create ticket)
   "I'm creating a ticket so we can follow up"

### Chat Handling
- Multi-tasking: Can handle 2-3 chats at once
- Queue: If wait >5 min, offer callback
- Escalation: "Let me get L2 support to help"
- Handoff: "Passing you to [name]"

---

## Module 6: Dealing with Difficult Customers

### Scenario: Angry/Frustrated Customer
**Their behavior**: Demanding, caps lock, blaming
**Your response**:
1. Stay calm and professional
2. Acknowledge frustration: "I understand this is frustrating"
3. Take responsibility: "I'm here to fix this"
4. Act immediately: "Let me help right now"
5. Escalate if needed: "Let me get more help"

**Example**:
```
"I understand this is frustrating. I'm really sorry
you had this experience. Let me get you back on track.

First, let's [action]. Can you try that while I 
investigate further?

I'll follow up within 2 hours with more info."
```

### Scenario: Refund Request
**Their behavior**: Unhappy, demanding money back
**Your response**:
1. **Don't argue** - policy is clear (30-day guarantee)
2. **Offer help first** - "Is there an issue we can fix?"
3. **Make it easy** - "I'll process the refund"
4. **Document** - note why (helps product team)
5. **Follow up** - email about what went wrong

**Example**:
```
"I'd love to help! Before we refund, was there 
a technical issue? Sometimes we can fix it in 5 minutes.

But if you're not a fit for File Genie, no problem.
Our 30-day guarantee is real - just reply and I'll 
process a full refund within 24 hours.

What happened? (helps us improve for future users)"
```

### Scenario: Unreasonable Request
**Their behavior**: Asking for something outside policy
**Your response**:
1. Be respectful
2. Explain the policy clearly
3. Offer what you CAN do
4. Don't apologize for policy

**Example**:
```
"I understand you'd like [request]. Our policy 
on [issue] is [explanation].

What I CAN do:
- [Alternative 1]
- [Alternative 2]

Would one of those help?"
```

---

## Module 7: Using Knowledge Base & Intercom

### Knowledge Base Articles You'll Use Most
1. **KB001**: System Requirements
2. **KB101**: Duplicates Not Detected
3. **KB104**: Recover Files from Backup
4. **KB106**: Is My Data Safe?
5. **KB202**: Backup & Recovery Guide

### Intercom Shortcuts
- Type "hello" → pre-written greeting
- Type "@support" → notifies team
- Type "KB:" → suggests KB articles
- Type "schedule" → book a callback

### When to Link KB
**Always link if**:
- User asks about installation → KB001
- User worried about safety → KB106
- User lost files → KB104
- User wants backup info → KB202
- User has technical issue → Relevant KB

**Format**:
```
"For more info, see our guide: [KB_LINK]"
```

---

## Module 8: Information Collection

### Required for Every Ticket
- [ ] Windows version (7/10/11)
- [ ] File Genie version (Help > About)
- [ ] Issue description (clear, detailed)
- [ ] Steps to reproduce (if technical)

### Optional (if technical)
- [ ] System specs (CPU, RAM, disk)
- [ ] Drive size/type (SSD, HDD, USB)
- [ ] Error message (screenshot helpful)
- [ ] When did it start?
- [ ] Antivirus software? (brand/version)
- [ ] Recent changes? (Windows update, etc.)

### Request Collection
```
"To help you faster, could you:
1. Check Windows version (Settings > System > About)
2. Find File Genie version (Help > About)
3. Take screenshot of error (if any)
4. Reply with those details

Then I can dig in!"
```

### Diagnostic Export
User can export from:
- File Genie Pro → Help → Export Diagnostics
- Saves to: Downloads/FileGeniePro_Diagnostics_*.zip
- Contains: Logs, system info, analysis data

---

## Module 9: Metrics & Monitoring (Team Lead)

### Daily Metrics
- Tickets in: Count
- Resolved: Count
- Average response time: Hours
- SLA compliance: %
- Customer satisfaction: Score (1-5)
- Escalations: Count + types
- Refunds processed: Count

### Weekly Report
```
WEEK X SUMMARY:

Total Tickets: 150
Resolved: 145
Backlog: 5

Avg Response: 2.3 hours
Avg Resolution: 18 hours
SLA Compliance: 96%

Top Issues:
1. Installation (15%)
2. License (12%)
3. Duplicates (10%)

Customer Satisfaction: 4.6/5

Escalations:
- Critical: 2 (both resolved)
- High: 8

Refunds: 3 (1 data safety, 2 not-fit)

Next week: Increase chat support
```

---

## Module 10: First Week Expectations

### Day 1 (May 27)
- Launch day (300-500 tickets expected)
- All hands on deck
- Focus on: Installation, license, first-use questions
- Expected response time: 2-4 hours
- Close when exhausted, others pick up

### Days 2-3 (May 28-29)
- Sustained volume (200-300 tickets/day)
- Mix of repeat issues + new issues
- Start building KB based on patterns
- Response time: 4-6 hours
- Team morale: stay positive!

### Days 4-7 (May 30 - June 2)
- Volume settling (100-150/day)
- Pattern recognition starts
- More complex issues emerge
- Response time: 6-12 hours (normal)
- Team adjusts to sustainable pace

### Week 2 (June 3-9)
- Routine established (50-100/day)
- Complex issues backfilled
- KB continuously updated
- Response time: 12-24 hours (SLA)
- Team rotates breaks

---

## Quick Reference: Top Issue Diagnosis Tree

```
User Issue
├─ Can't install?
│  └─ Check: Disk space, antivirus, Windows version
│     → Link KB001
│
├─ License won't activate?
│  └─ Check: Email arrived?, typo?, other computer?
│     → Link activation email or re-send code
│
├─ Analysis finds 0 duplicates?
│  └─ Check: Excluded folders, cache, file types
│     → Clear cache + rescan
│
├─ Where did my files go?
│  └─ Check: Results tab, moved files report
│     → Navigate to new location shown in results
│
├─ Lost/missing files?
│  └─ Check: Backup available? Date? Size?
│     → Restore from backup immediately
│     → Link KB104
│
├─ Scan too slow?
│  └─ Check: Drive size, type, RAM usage
│     → Close other programs, larger drives = slower
│
├─ Optimization failed?
│  └─ Check: Error message, partial completion?
│     → Restore backup, try with admin, disable AV
│
├─ Is it safe/will I lose data?
│  └─ Reassure: Backup exists, rollback available
│     → Link KB106
│
├─ General refund request?
│  └─ Offer to help first, then process refund
│     → Link 30-day money-back guarantee
│
└─ Everything else?
   └─ Provide KB link, ask for clarification
      → Create ticket for L2 support
```

---

## Success Stories (Use for Morale)

### Example 1: Support Saves the Day
```
"Thanks for your help! I panicked when I couldn't 
find my photos, but your link to the recovery 
guide got them back in 15 minutes. Awesome tool!"
```

### Example 2: Refund Request Turned Around
```
"Thought I'd need a refund, but support helped 
me troubleshoot in chat. Worked perfectly after 
closing Antivirus. 5 stars!"
```

### Example 3: Enterprise Customer
```
"We tested File Genie on our 100 workstations. 
Support helped us script the deployment. 
Company-wide rollout successful!"
```

---

## Training Checklist

- [ ] Completed Module 1: Product Knowledge
- [ ] Completed Module 2: Top 10 Issues
- [ ] Completed Module 3: Response Templates
- [ ] Completed Module 4: Escalation Guide
- [ ] Completed Module 5: Live Chat Protocol
- [ ] Completed Module 6: Difficult Customers
- [ ] Completed Module 7: KB & Tools
- [ ] Completed Module 8: Information Collection
- [ ] Completed Module 9: Metrics
- [ ] Completed Module 10: Week 1 Expectations
- [ ] Read: SUPPORT_SETUP.md (overall structure)
- [ ] Bookmarked: KB articles
- [ ] Tested: Intercom interface
- [ ] Practiced: Response templates
- [ ] **Ready for launch!**

---

## Support Resources

**Internal**:
- Intercom: https://intercom.com/filegeniepro
- Knowledge Base: https://help.filegeniepro.com
- Status Page: https://status.filegeniepro.com
- Slack: #support, #dev-escalation
- Email: support@filegeniepro.com, lead-support@filegeniepro.com

**External**:
- Website: https://filegeniepro.com
- Downloads: https://filegeniepro.com/download
- License: https://filegeniepro.com/license
- Refund Policy: https://filegeniepro.com/refund

**Emergency**:
- Critical bug: #dev-escalation Slack + @engineering
- Data loss: Immediately escalate + full refund offered
- Server down: Post on status page, notify users

---

**Training Complete! Ready for Launch on May 27, 2026.**
