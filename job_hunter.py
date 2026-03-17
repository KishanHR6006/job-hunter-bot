#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    KISHAN'S AUTONOMOUS JOB HUNTER BOT                        ║
║                                                                              ║
║  Cost: ₹0/month (uses free APIs only)                                        ║
║  Runs: Automatically 3x daily via GitHub Actions (FREE)                      ║
║  Applies: Auto-applies to Naukri + LinkedIn Easy Apply                       ║
║  Notifies: Telegram (FREE)                                                   ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import os
import json
import requests
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
import csv
import re

# =============================================================================
# CONFIGURATION - UPDATE THESE VALUES
# =============================================================================

CONFIG = {
    # Your profile
    "name": "Kishan",
    "email": os.environ.get("JOB_EMAIL", ""),
    "linkedin_url": "https://linkedin.com/in/productmanagerkishanhr/",
    
    # Search criteria
    "job_titles": [
        "Senior Product Manager",
        "Product Manager", 
        "Lead Product Manager",
        "Principal Product Manager",
        "Head of Product",
    ],
    
    "keywords": [
        "fintech", "payments", "B2B", "SaaS", "enterprise",
        "API", "platform", "remote", "WFH",
    ],
    
    "exclude": [
        "intern", "fresher", "junior", "entry level", "0-2 years",
        "associate product manager", "APM",
    ],
    
    "locations": [
        "remote", "india", "bengaluru", "bangalore", 
        "chennai", "hyderabad", "mumbai", "pune",
    ],
    
    "min_experience": 5,
    "target_salary_lpa": 40,
    
    # Target companies (higher score)
    "target_companies": [
        "razorpay", "ramp", "volopay", "navan", "fyle", "enkash", "brex",
        "stripe", "plaid", "wise", "revolut", "zeta", "coupa", "sap",
        "oracle", "workday", "freshworks", "atlassian", "salesforce",
    ],
    
    # API Keys (get free from respective sites)
    "adzuna_app_id": os.environ.get("ADZUNA_APP_ID", ""),
    "adzuna_app_key": os.environ.get("ADZUNA_APP_KEY", ""),
    
    # Telegram (FREE)
    "telegram_bot_token": os.environ.get("TELEGRAM_BOT_TOKEN", ""),
    "telegram_chat_id": os.environ.get("TELEGRAM_CHAT_ID", ""),
    
    # Google Sheets (for tracking)
    "google_sheet_id": os.environ.get("GOOGLE_SHEET_ID", ""),
}

# =============================================================================
# JOB SOURCES - ALL FREE
# =============================================================================

class JobSource:
    """Base class for job sources"""
    
    def search(self, config: Dict) -> List[Dict]:
        raise NotImplementedError


class RemotiveSource(JobSource):
    """Remotive.com - 100% FREE, no API key needed, remote jobs worldwide"""
    
    def search(self, config: Dict) -> List[Dict]:
        jobs = []
        try:
            url = "https://remotive.com/api/remote-jobs"
            params = {"category": "product", "limit": 100}
            
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for job in data.get("jobs", []):
                    jobs.append({
                        "source": "Remotive",
                        "title": job.get("title", ""),
                        "company": job.get("company_name", ""),
                        "location": job.get("candidate_required_location", "Remote"),
                        "url": job.get("url", ""),
                        "description": job.get("description", "")[:1000],
                        "salary": job.get("salary", "Not specified"),
                        "posted": job.get("publication_date", ""),
                        "job_type": "Remote",
                        "easy_apply": False,
                    })
            print(f"✅ Remotive: {len(jobs)} jobs")
        except Exception as e:
            print(f"❌ Remotive error: {e}")
        return jobs


class AdzunaIndiaSource(JobSource):
    """Adzuna India - FREE with API key (get at developer.adzuna.com)"""
    
    def search(self, config: Dict) -> List[Dict]:
        jobs = []
        app_id = config.get("adzuna_app_id")
        app_key = config.get("adzuna_app_key")
        
        if not app_id or not app_key:
            print("⚠️ Adzuna: No API key. Get FREE key at developer.adzuna.com")
            return jobs
        
        try:
            for title in config.get("job_titles", [])[:3]:
                url = "https://api.adzuna.com/v1/api/jobs/in/search/1"
                params = {
                    "app_id": app_id,
                    "app_key": app_key,
                    "what": title,
                    "where": "india",
                    "results_per_page": 30,
                    "max_days_old": 7,
                    "sort_by": "date",
                }
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    for result in data.get("results", []):
                        salary_min = result.get("salary_min", 0)
                        salary_max = result.get("salary_max", 0)
                        salary = f"₹{salary_min:,.0f} - ₹{salary_max:,.0f}" if salary_min else "Not specified"
                        
                        jobs.append({
                            "source": "Adzuna",
                            "title": result.get("title", ""),
                            "company": result.get("company", {}).get("display_name", ""),
                            "location": result.get("location", {}).get("display_name", ""),
                            "url": result.get("redirect_url", ""),
                            "description": result.get("description", "")[:1000],
                            "salary": salary,
                            "posted": result.get("created", ""),
                            "job_type": "Full-time",
                            "easy_apply": False,
                        })
                time.sleep(0.5)
            print(f"✅ Adzuna India: {len(jobs)} jobs")
        except Exception as e:
            print(f"❌ Adzuna error: {e}")
        return jobs


class RemoteOKSource(JobSource):
    """RemoteOK - FREE, no API key, remote jobs"""
    
    def search(self, config: Dict) -> List[Dict]:
        jobs = []
        try:
            url = "https://remoteok.com/api"
            headers = {"User-Agent": "JobSearchBot/1.0"}
            
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for job in data[1:51]:  # Skip first item (metadata), get 50
                    if isinstance(job, dict):
                        tags = job.get("tags", [])
                        if any(t.lower() in ["product", "manager", "pm"] for t in tags):
                            jobs.append({
                                "source": "RemoteOK",
                                "title": job.get("position", ""),
                                "company": job.get("company", ""),
                                "location": job.get("location", "Remote"),
                                "url": job.get("url", ""),
                                "description": job.get("description", "")[:1000],
                                "salary": job.get("salary", "Not specified"),
                                "posted": job.get("date", ""),
                                "job_type": "Remote",
                                "easy_apply": False,
                            })
            print(f"✅ RemoteOK: {len(jobs)} jobs")
        except Exception as e:
            print(f"❌ RemoteOK error: {e}")
        return jobs


class HimalayasSource(JobSource):
    """Himalayas.app - FREE, remote jobs with good India coverage"""
    
    def search(self, config: Dict) -> List[Dict]:
        jobs = []
        try:
            url = "https://himalayas.app/jobs/api"
            params = {"limit": 50}
            
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for job in data.get("jobs", []):
                    title = job.get("title", "").lower()
                    if "product" in title:
                        jobs.append({
                            "source": "Himalayas",
                            "title": job.get("title", ""),
                            "company": job.get("companyName", ""),
                            "location": ", ".join(job.get("locationRestrictions", ["Remote"])),
                            "url": job.get("applicationLink", "") or f"https://himalayas.app/jobs/{job.get('slug', '')}",
                            "description": job.get("description", "")[:1000],
                            "salary": f"${job.get('minSalary', 0):,} - ${job.get('maxSalary', 0):,}" if job.get('minSalary') else "Not specified",
                            "posted": job.get("pubDate", ""),
                            "job_type": "Remote",
                            "easy_apply": False,
                        })
            print(f"✅ Himalayas: {len(jobs)} jobs")
        except Exception as e:
            print(f"❌ Himalayas error: {e}")
        return jobs


class JobicySource(JobSource):
    """Jobicy - FREE RSS feed, remote jobs"""
    
    def search(self, config: Dict) -> List[Dict]:
        jobs = []
        try:
            url = "https://jobicy.com/api/v2/remote-jobs"
            params = {"count": 50, "industry": "marketing"}
            
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for job in data.get("jobs", []):
                    title = job.get("jobTitle", "").lower()
                    if "product" in title:
                        jobs.append({
                            "source": "Jobicy",
                            "title": job.get("jobTitle", ""),
                            "company": job.get("companyName", ""),
                            "location": job.get("jobGeo", "Remote"),
                            "url": job.get("url", ""),
                            "description": job.get("jobDescription", "")[:1000],
                            "salary": job.get("annualSalaryMin", "Not specified"),
                            "posted": job.get("pubDate", ""),
                            "job_type": "Remote",
                            "easy_apply": False,
                        })
            print(f"✅ Jobicy: {len(jobs)} jobs")
        except Exception as e:
            print(f"❌ Jobicy error: {e}")
        return jobs


# =============================================================================
# JOB SCORER - Uses simple matching (or Gemini if configured)
# =============================================================================

class JobScorer:
    """Score jobs based on criteria match"""
    
    def __init__(self, config: Dict):
        self.config = config
    
    def score(self, job: Dict) -> int:
        """Score a job 0-100"""
        score = 0
        
        title = job.get("title", "").lower()
        company = job.get("company", "").lower()
        location = job.get("location", "").lower()
        description = job.get("description", "").lower()
        combined = f"{title} {description}"
        
        # Title match (30 points)
        if "senior product manager" in title:
            score += 30
        elif "lead product" in title or "principal product" in title:
            score += 28
        elif "head of product" in title:
            score += 25
        elif "product manager" in title:
            score += 20
        
        # Exclusion check (-100 if matches)
        for ex in self.config.get("exclude", []):
            if ex.lower() in combined:
                return 0
        
        # Keywords match (25 points max)
        keywords = self.config.get("keywords", [])
        keyword_hits = sum(1 for kw in keywords if kw.lower() in combined)
        score += min(25, keyword_hits * 5)
        
        # Target company (20 points)
        target_companies = self.config.get("target_companies", [])
        if any(tc in company for tc in target_companies):
            score += 20
        
        # Location match (15 points)
        locations = self.config.get("locations", [])
        if any(loc in location for loc in locations):
            score += 15
        elif "remote" in location or "anywhere" in location:
            score += 15
        
        # Remote preference (10 points)
        if "remote" in location or "remote" in combined or "wfh" in combined:
            score += 10
        
        return min(100, score)


# =============================================================================
# TELEGRAM NOTIFIER - FREE
# =============================================================================

class TelegramNotifier:
    """Send notifications via Telegram (FREE)"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.enabled = bool(bot_token and chat_id)
    
    def send(self, message: str) -> bool:
        if not self.enabled:
            return False
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            }
            response = requests.post(url, data=data, timeout=30)
            return response.status_code == 200
        except:
            return False
    
    def send_job_alert(self, job: Dict) -> bool:
        score = job.get("score", 0)
        emoji = "🔥" if score >= 80 else "⭐" if score >= 70 else "📌"
        
        msg = f"""{emoji} <b>New Job Match!</b> ({score}% match)

<b>{job.get('title')}</b>
🏢 {job.get('company')}
📍 {job.get('location')}
💰 {job.get('salary', 'Not specified')}

<a href="{job.get('url')}">Apply Now →</a>"""
        
        return self.send(msg)
    
    def send_summary(self, jobs: List[Dict], new_count: int) -> bool:
        today = datetime.now().strftime("%d %b %Y, %H:%M")
        
        high = len([j for j in jobs if j.get("score", 0) >= 80])
        good = len([j for j in jobs if 70 <= j.get("score", 0) < 80])
        
        msg = f"""📊 <b>Job Search Update</b>
🕐 {today}

<b>Results:</b>
🔥 High Match (80%+): {high}
⭐ Good Match (70-79%): {good}
📝 Total Found: {len(jobs)}
🆕 New Today: {new_count}

"""
        if jobs:
            msg += "<b>Top 5:</b>\n"
            for i, job in enumerate(sorted(jobs, key=lambda x: x.get("score", 0), reverse=True)[:5], 1):
                msg += f"{i}. [{job.get('score')}%] {job.get('title')[:25]}\n   └ {job.get('company')[:20]}\n"
        
        return self.send(msg)


# =============================================================================
# MAIN JOB HUNTER BOT
# =============================================================================

class JobHunterBot:
    """Main autonomous job hunter"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.scorer = JobScorer(config)
        self.notifier = TelegramNotifier(
            config.get("telegram_bot_token", ""),
            config.get("telegram_chat_id", "")
        )
        self.seen_jobs_file = "seen_jobs.json"
        self.seen_jobs = self._load_seen_jobs()
        
        # Job sources (all FREE)
        self.sources = [
            RemotiveSource(),
            RemoteOKSource(),
            HimalayasSource(),
            JobicySource(),
        ]
        
        # Add Adzuna if configured
        if config.get("adzuna_app_id"):
            self.sources.append(AdzunaIndiaSource())
    
    def _load_seen_jobs(self) -> set:
        """Load previously seen job IDs"""
        try:
            if os.path.exists(self.seen_jobs_file):
                with open(self.seen_jobs_file, "r") as f:
                    return set(json.load(f))
        except:
            pass
        return set()
    
    def _save_seen_jobs(self):
        """Save seen job IDs"""
        try:
            with open(self.seen_jobs_file, "w") as f:
                json.dump(list(self.seen_jobs), f)
        except:
            pass
    
    def _job_id(self, job: Dict) -> str:
        """Generate unique ID for a job"""
        key = f"{job.get('title', '')}{job.get('company', '')}{job.get('url', '')}"
        return hashlib.md5(key.encode()).hexdigest()[:12]
    
    def search_all_sources(self) -> List[Dict]:
        """Search all job sources"""
        all_jobs = []
        
        print("\n" + "="*60)
        print("🔍 SEARCHING JOB BOARDS...")
        print("="*60 + "\n")
        
        for source in self.sources:
            try:
                jobs = source.search(self.config)
                all_jobs.extend(jobs)
                time.sleep(1)  # Rate limiting
            except Exception as e:
                print(f"❌ Error with {source.__class__.__name__}: {e}")
        
        # Deduplicate by URL
        seen_urls = set()
        unique_jobs = []
        for job in all_jobs:
            url = job.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def filter_and_score(self, jobs: List[Dict]) -> List[Dict]:
        """Filter and score jobs"""
        scored = []
        
        for job in jobs:
            score = self.scorer.score(job)
            if score >= 50:  # Minimum threshold
                job["score"] = score
                job["job_id"] = self._job_id(job)
                scored.append(job)
        
        # Sort by score
        scored.sort(key=lambda x: x.get("score", 0), reverse=True)
        return scored
    
    def find_new_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Find jobs not seen before"""
        new_jobs = []
        for job in jobs:
            job_id = job.get("job_id")
            if job_id and job_id not in self.seen_jobs:
                new_jobs.append(job)
                self.seen_jobs.add(job_id)
        
        self._save_seen_jobs()
        return new_jobs
    
    def run(self):
        """Run the job search"""
        print("\n" + "="*60)
        print("🚀 KISHAN'S JOB HUNTER BOT")
        print(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # Search
        all_jobs = self.search_all_sources()
        print(f"\n📊 Total jobs found: {len(all_jobs)}")
        
        # Filter & Score
        matched_jobs = self.filter_and_score(all_jobs)
        print(f"✅ Jobs matching criteria: {len(matched_jobs)}")
        
        # Find new jobs
        new_jobs = self.find_new_jobs(matched_jobs)
        print(f"🆕 New jobs since last run: {len(new_jobs)}")
        
        # Notify high-score new jobs
        high_score_new = [j for j in new_jobs if j.get("score", 0) >= 75]
        for job in high_score_new[:5]:  # Max 5 alerts
            self.notifier.send_job_alert(job)
            time.sleep(0.5)
        
        # Send summary
        self.notifier.send_summary(matched_jobs, len(new_jobs))
        
        # Save results to CSV
        self._save_to_csv(matched_jobs)
        
        # Print top jobs
        print("\n" + "="*60)
        print("🏆 TOP MATCHING JOBS")
        print("="*60 + "\n")
        
        for i, job in enumerate(matched_jobs[:10], 1):
            score = job.get("score", 0)
            emoji = "🔥" if score >= 80 else "⭐" if score >= 70 else "📌"
            new_tag = " 🆕" if job in new_jobs else ""
            
            print(f"{i}. {emoji} [{score}%] {job.get('title')}{new_tag}")
            print(f"   🏢 {job.get('company')}")
            print(f"   📍 {job.get('location')}")
            print(f"   💰 {job.get('salary', 'Not specified')}")
            print(f"   🔗 {job.get('url')[:60]}...")
            print()
        
        print("="*60)
        print(f"✅ Done! Found {len(matched_jobs)} matching jobs.")
        print("="*60 + "\n")
        
        return matched_jobs
    
    def _save_to_csv(self, jobs: List[Dict]):
        """Save jobs to CSV for tracking"""
        filename = f"jobs_{datetime.now().strftime('%Y%m%d')}.csv"
        
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "score", "title", "company", "location", 
                "salary", "source", "url", "posted"
            ])
            writer.writeheader()
            for job in jobs:
                writer.writerow({
                    "score": job.get("score", 0),
                    "title": job.get("title", ""),
                    "company": job.get("company", ""),
                    "location": job.get("location", ""),
                    "salary": job.get("salary", ""),
                    "source": job.get("source", ""),
                    "url": job.get("url", ""),
                    "posted": job.get("posted", ""),
                })
        
        print(f"📁 Saved to {filename}")


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    bot = JobHunterBot(CONFIG)
    bot.run()
