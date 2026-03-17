# 🚀 Kishan's Autonomous Job Hunter Bot

**Cost: ₹0/month** | **Runs: 3x daily automatically** | **Notifies: Telegram**

## What This Bot Does

✅ Searches 5+ job boards automatically (Remotive, RemoteOK, Himalayas, Jobicy, Adzuna)  
✅ Filters for: Senior PM, Fintech/SaaS, Remote, India-based, ₹40+ LPA  
✅ Scores jobs 0-100 based on your criteria  
✅ Sends Telegram alerts for high-match jobs  
✅ Tracks seen jobs (no duplicates)  
✅ Saves daily CSV reports  
✅ Runs 3x daily via GitHub Actions (FREE)  

---

## ⚡ Quick Setup (15 minutes)

### Step 1: Create GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `job-hunter-bot` (make it **Private**)
3. Click "Create repository"

### Step 2: Upload Bot Files

Upload these files to your repo:
```
job-hunter-bot/
├── job_hunter.py
├── .github/
│   └── workflows/
│       └── job_hunter.yml
└── README.md
```

### Step 3: Set Up Telegram Bot (FREE)

1. Open Telegram, search for **@BotFather**
2. Send `/newbot`
3. Name: `Kishan Job Bot`
4. Username: `kishan_job_hunter_bot` (must be unique)
5. **Copy the BOT TOKEN** (looks like `123456789:ABCdefGHI...`)

6. Start chat with your new bot (search for it, click Start)
7. Search for **@userinfobot**, send `/start`
8. **Copy your CHAT ID** (a number like `123456789`)

### Step 4: Get Adzuna API Key (FREE)

1. Go to [developer.adzuna.com](https://developer.adzuna.com/)
2. Sign up (free)
3. Create an app
4. **Copy APP ID and APP KEY**

### Step 5: Add Secrets to GitHub

1. Go to your repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret** and add these:

| Secret Name | Value |
|-------------|-------|
| `TELEGRAM_BOT_TOKEN` | Your bot token from Step 3 |
| `TELEGRAM_CHAT_ID` | Your chat ID from Step 3 |
| `ADZUNA_APP_ID` | Your Adzuna app ID |
| `ADZUNA_APP_KEY` | Your Adzuna app key |

### Step 6: Enable GitHub Actions

1. Go to your repo → **Actions** tab
2. Click "I understand my workflows, go ahead and enable them"
3. Click on "Autonomous Job Hunter" workflow
4. Click "Run workflow" to test

---

## 📱 What You'll Get

Every day at 6 AM, 12 PM, and 6 PM IST, you'll receive:

### Instant Alerts (for 75%+ matches)
```
🔥 New Job Match! (85% match)

Senior Product Manager
🏢 Stripe
📍 Remote - India
💰 $120,000 - $160,000

Apply Now →
```

### Daily Summary
```
📊 Job Search Update
🕐 18 Mar 2026, 18:30

Results:
🔥 High Match (80%+): 3
⭐ Good Match (70-79%): 8
📝 Total Found: 45
🆕 New Today: 12

Top 5:
1. [92%] Senior Product Manager
   └ Ramp
2. [88%] Lead PM - Payments
   └ Stripe
...
```

---

## 🎯 Customizing Your Search

Edit `job_hunter.py` to change:

```python
CONFIG = {
    # Job titles to search
    "job_titles": [
        "Senior Product Manager",
        "Lead Product Manager",
        # Add more...
    ],
    
    # Keywords that boost score
    "keywords": [
        "fintech", "payments", "B2B", "SaaS",
        # Add more...
    ],
    
    # Words that disqualify jobs
    "exclude": [
        "intern", "junior", "entry level",
        # Add more...
    ],
    
    # Target companies (higher score)
    "target_companies": [
        "razorpay", "stripe", "ramp",
        # Add more...
    ],
}
```

---

## 💰 Cost Breakdown

| Component | Cost |
|-----------|------|
| GitHub Actions | ₹0 (2000 min/month free) |
| Remotive API | ₹0 |
| RemoteOK API | ₹0 |
| Himalayas API | ₹0 |
| Jobicy API | ₹0 |
| Adzuna API | ₹0 (5000 calls/month free) |
| Telegram | ₹0 |
| **TOTAL** | **₹0/month** |

---

## 🔧 Adding More Job Sources

### LinkedIn (via unofficial API)
Requires browser automation - see `linkedin_bot.py`

### Naukri (via browser automation)
Requires Selenium - see `naukri_bot.py`

### Wellfound (AngelList)
Manual check recommended: [wellfound.com/role/l/product-manager/india](https://wellfound.com/role/l/product-manager/india)

---

## 📊 Tracking Applications

Jobs are saved to CSV daily. You can:
1. Download from GitHub Actions artifacts
2. Import to Google Sheets for tracking
3. Connect to Notion via Zapier

---

## ❓ FAQ

**Q: Why not auto-apply?**
A: Auto-applying reduces response rates. This bot finds the best matches, you apply manually with tailored resumes.

**Q: How many jobs will I find?**
A: Typically 30-60 matching jobs per day across all sources.

**Q: Can I change the schedule?**
A: Yes, edit `.github/workflows/job_hunter.yml` cron expressions.

**Q: What if I miss a notification?**
A: All jobs are saved to CSV. Check GitHub Actions artifacts.

---

## 🆘 Troubleshooting

**No Telegram messages?**
- Check bot token and chat ID are correct
- Make sure you started a chat with your bot

**No jobs found?**
- Check if GitHub Actions ran (Actions tab)
- Verify API keys are set correctly

**Want to test locally?**
```bash
export TELEGRAM_BOT_TOKEN="your_token"
export TELEGRAM_CHAT_ID="your_id"
python job_hunter.py
```

---

## 📈 Maximizing Response Rates

1. **Apply within 24 hours** of finding a job
2. **Tailor your resume** for each high-score job
3. **Include keywords** from the job description
4. **Follow up** on LinkedIn after applying
5. **Track everything** in a spreadsheet

Good luck! 🍀
