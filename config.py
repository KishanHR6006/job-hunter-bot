"""
Kishan's Autonomous Job Search Bot - Configuration
===================================================
Customized for: Senior PM roles, Fintech/SaaS, Remote, India-based, ₹40+ LPA

This bot runs autonomously on schedule and:
1. Searches multiple job boards (India + Remote friendly)
2. Filters jobs matching your criteria
3. Auto-applies where possible
4. Tracks all applications
5. Sends you daily updates via Telegram

COST: ₹0 (uses free APIs + your existing Gemini API)
"""

# =============================================================================
# YOUR PROFILE - CUSTOMIZE THIS
# =============================================================================

PROFILE = {
    "name": "Kishan",
    "email": "YOUR_EMAIL@gmail.com",  # UPDATE THIS
    "phone": "+91XXXXXXXXXX",  # UPDATE THIS
    "linkedin": "linkedin.com/in/productmanagerkishanhr/",
    "current_role": "Senior Product Manager",
    "experience_years": 9,
    "current_company": "RazorpayX",
    "location": "Bengaluru, India",
    "willing_to_relocate": False,
}

# =============================================================================
# JOB SEARCH CRITERIA
# =============================================================================

SEARCH_CRITERIA = {
    # Job titles to search for
    "titles": [
        "Senior Product Manager",
        "Product Manager",
        "Lead Product Manager",
        "Principal Product Manager",
        "Group Product Manager",
        "Director of Product",
        "Head of Product",
    ],
    
    # Keywords that MUST appear in job description
    "required_keywords": [
        # At least one from each group should match
    ],
    
    # Keywords that boost relevance score
    "preferred_keywords": [
        "fintech", "payments", "banking", "B2B", "SaaS", 
        "enterprise", "API", "platform", "integration",
        "ERP", "NetSuite", "Oracle", "procurement", "P2P",
        "payroll", "compliance", "GST", "TDS",
        "remote", "work from home", "WFH", "hybrid",
    ],
    
    # Keywords that disqualify a job
    "exclude_keywords": [
        "intern", "internship", "fresher", "entry level",
        "0-2 years", "1-3 years", "junior",
        "associate product manager", "APM",
    ],
    
    # Minimum salary (in LPA for India, USD for international)
    "min_salary_inr_lpa": 40,
    "min_salary_usd_yearly": 80000,
    
    # Location preferences
    "locations": [
        "Remote", "Work from Home", "WFH",
        "Bengaluru", "Bangalore", "Chennai", "Hyderabad",
        "Mumbai", "Pune", "India",
    ],
    
    # Remote preference (True = prefer remote)
    "prefer_remote": True,
    
    # Company preferences
    "target_companies": [
        # Fintech
        "Razorpay", "Ramp", "Volopay", "Navan", "Fyle", "Enkash", "Brex",
        "Stripe", "Plaid", "Wise", "Revolut", "Zeta",
        # Enterprise/ERP
        "Coupa", "SAP Labs India", "Oracle India", "Workday India",
        "Sage", "Intuit", "Freshworks",
        # B2B SaaS
        "Atlassian", "Notion", "Slack", "Figma", "Canva",
        "Salesforce", "HubSpot", "Zoho",
    ],
    
    # Experience range
    "min_experience": 5,
    "max_experience": 15,
}

# =============================================================================
# JOB BOARDS TO SEARCH (FREE APIs)
# =============================================================================

JOB_SOURCES = {
    # Remote-friendly boards that work for India
    "remotive": {
        "enabled": True,
        "api_url": "https://remotive.com/api/remote-jobs",
        "categories": ["product", "marketing", "software-dev"],
        "free": True,
    },
    "adzuna_india": {
        "enabled": True,
        "api_url": "https://api.adzuna.com/v1/api/jobs/in/search/1",
        "requires_key": True,  # Free key from developer.adzuna.com
        "free": True,
    },
    "wellfound": {
        "enabled": True,
        "scrape_url": "https://wellfound.com/role/l/product-manager/india",
        "free": True,
    },
    "linkedin": {
        "enabled": True,
        "requires_login": True,
        "use_bot": True,  # Use LinkedIn Easy Apply bot
    },
    "naukri": {
        "enabled": True,
        "requires_login": True,
        "use_bot": True,  # Use Naukri auto-apply bot
    },
    "indeed_india": {
        "enabled": True,
        "scrape_url": "https://in.indeed.com/jobs",
        "free": True,
    },
    "glassdoor": {
        "enabled": False,  # Requires account
        "free": False,
    },
}

# =============================================================================
# NOTIFICATIONS - TELEGRAM (FREE)
# =============================================================================

TELEGRAM = {
    "enabled": True,
    "bot_token": "YOUR_TELEGRAM_BOT_TOKEN",  # Get from @BotFather
    "chat_id": "YOUR_CHAT_ID",  # Get from @userinfobot
    
    # What to notify
    "notify_on": {
        "new_matches": True,      # New jobs matching criteria
        "applications": True,     # When bot applies to a job
        "errors": True,           # Any errors
        "daily_summary": True,    # Daily summary at 9 AM
    },
}

# =============================================================================
# SCHEDULE (RUNS AUTOMATICALLY)
# =============================================================================

SCHEDULE = {
    # When to search for new jobs
    "search_times": ["06:00", "12:00", "18:00"],  # IST
    
    # When to send daily summary
    "summary_time": "09:00",  # IST
    
    # When to auto-apply (LinkedIn Easy Apply, Naukri)
    "auto_apply_times": ["07:00", "19:00"],  # IST
    
    # Maximum applications per day (safety limit)
    "max_daily_applications": 50,
}

# =============================================================================
# GOOGLE SHEETS TRACKING (FREE)
# =============================================================================

GOOGLE_SHEETS = {
    "enabled": True,
    "spreadsheet_name": "Job_Applications_Tracker",
    "credentials_file": "credentials.json",  # Google Service Account
    
    # Columns to track
    "columns": [
        "Date", "Company", "Role", "Location", "Salary", 
        "Source", "URL", "Status", "Applied", "Response", "Notes"
    ],
}

# =============================================================================
# AI SCORING (Uses your FREE Gemini API)
# =============================================================================

AI_SCORING = {
    "enabled": True,
    "provider": "gemini",  # Uses free Gemini API
    "model": "gemini-1.5-flash",  # Fast and free
    
    # Minimum score to auto-apply (0-100)
    "min_score_to_apply": 70,
    
    # Score weights
    "weights": {
        "title_match": 25,
        "keywords_match": 20,
        "company_match": 15,
        "salary_match": 15,
        "location_match": 15,
        "experience_match": 10,
    },
}

# =============================================================================
# RESUME & COVER LETTER
# =============================================================================

RESUME = {
    "default_path": "resume/Kishan_Senior_PM_Resume.pdf",
    "tailored_folder": "resume/tailored/",  # AI-generated tailored versions
    
    # Generate tailored resume for high-score jobs
    "auto_tailor": True,
    "tailor_threshold": 80,  # Score above which to create tailored resume
}

COVER_LETTER = {
    "enabled": True,
    "template_path": "templates/cover_letter.txt",
    "auto_generate": True,  # Use AI to generate
}
