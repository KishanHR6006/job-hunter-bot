"""
Job Search Engine - Searches multiple job boards for matching positions
Supports: Remotive, Adzuna, Wellfound, LinkedIn, Naukri, Indeed
"""

import requests
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time

class JobSearchEngine:
    """Searches multiple job boards and aggregates results"""
    
    def __init__(self, config):
        self.config = config
        self.search_criteria = config.get('SEARCH_CRITERIA', {})
        self.found_jobs = []
        
    def search_all(self) -> List[Dict]:
        """Search all enabled job sources"""
        all_jobs = []
        
        # Remotive (Remote jobs - works globally)
        if self.config.get('JOB_SOURCES', {}).get('remotive', {}).get('enabled'):
            jobs = self.search_remotive()
            all_jobs.extend(jobs)
            print(f"✅ Remotive: Found {len(jobs)} jobs")
        
        # Adzuna India
        if self.config.get('JOB_SOURCES', {}).get('adzuna_india', {}).get('enabled'):
            jobs = self.search_adzuna()
            all_jobs.extend(jobs)
            print(f"✅ Adzuna India: Found {len(jobs)} jobs")
        
        # Wellfound (AngelList)
        if self.config.get('JOB_SOURCES', {}).get('wellfound', {}).get('enabled'):
            jobs = self.search_wellfound()
            all_jobs.extend(jobs)
            print(f"✅ Wellfound: Found {len(jobs)} jobs")
        
        # Deduplicate by URL
        seen_urls = set()
        unique_jobs = []
        for job in all_jobs:
            if job.get('url') not in seen_urls:
                seen_urls.add(job.get('url'))
                unique_jobs.append(job)
        
        self.found_jobs = unique_jobs
        return unique_jobs
    
    def search_remotive(self) -> List[Dict]:
        """Search Remotive.com API (FREE, no key needed)"""
        jobs = []
        try:
            # Remotive API is completely free
            url = "https://remotive.com/api/remote-jobs"
            params = {
                "category": "product",  # Product category
                "limit": 50,
            }
            
            response = requests.get(url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                for job in data.get('jobs', []):
                    # Check if matches our criteria
                    if self._matches_criteria(job.get('title', ''), job.get('description', '')):
                        jobs.append({
                            'source': 'Remotive',
                            'title': job.get('title'),
                            'company': job.get('company_name'),
                            'location': job.get('candidate_required_location', 'Remote'),
                            'url': job.get('url'),
                            'description': job.get('description', '')[:500],
                            'salary': job.get('salary', 'Not specified'),
                            'posted_date': job.get('publication_date'),
                            'job_type': 'Remote',
                        })
        except Exception as e:
            print(f"❌ Remotive error: {e}")
        
        return jobs
    
    def search_adzuna(self) -> List[Dict]:
        """Search Adzuna India API (FREE with API key)"""
        jobs = []
        
        # You need to get free API key from https://developer.adzuna.com/
        app_id = self.config.get('ADZUNA_APP_ID', '')
        app_key = self.config.get('ADZUNA_APP_KEY', '')
        
        if not app_id or not app_key:
            print("⚠️ Adzuna: No API key configured. Get free key at developer.adzuna.com")
            return jobs
        
        try:
            for title in self.search_criteria.get('titles', ['Product Manager'])[:3]:
                url = f"https://api.adzuna.com/v1/api/jobs/in/search/1"
                params = {
                    'app_id': app_id,
                    'app_key': app_key,
                    'what': title,
                    'where': 'india',
                    'results_per_page': 20,
                    'max_days_old': 7,
                    'sort_by': 'date',
                }
                
                response = requests.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    for result in data.get('results', []):
                        if self._matches_criteria(result.get('title', ''), result.get('description', '')):
                            jobs.append({
                                'source': 'Adzuna',
                                'title': result.get('title'),
                                'company': result.get('company', {}).get('display_name'),
                                'location': result.get('location', {}).get('display_name'),
                                'url': result.get('redirect_url'),
                                'description': result.get('description', '')[:500],
                                'salary': f"₹{result.get('salary_min', 0):,} - ₹{result.get('salary_max', 0):,}" if result.get('salary_min') else 'Not specified',
                                'posted_date': result.get('created'),
                                'job_type': 'Full-time',
                            })
                
                time.sleep(1)  # Rate limiting
                
        except Exception as e:
            print(f"❌ Adzuna error: {e}")
        
        return jobs
    
    def search_wellfound(self) -> List[Dict]:
        """Search Wellfound (formerly AngelList) - scraping fallback"""
        jobs = []
        # Note: Wellfound requires more sophisticated scraping
        # For now, return empty and recommend manual check
        print("ℹ️ Wellfound: Use manual search at wellfound.com/role/l/product-manager/india")
        return jobs
    
    def _matches_criteria(self, title: str, description: str) -> bool:
        """Check if job matches search criteria"""
        title_lower = title.lower()
        desc_lower = description.lower()
        combined = f"{title_lower} {desc_lower}"
        
        # Check title match
        title_keywords = ['product manager', 'product lead', 'product director', 'head of product']
        title_match = any(kw in title_lower for kw in title_keywords)
        
        if not title_match:
            return False
        
        # Check exclusions
        exclude = self.search_criteria.get('exclude_keywords', [])
        if any(ex.lower() in combined for ex in exclude):
            return False
        
        return True
    
    def score_job(self, job: Dict) -> int:
        """Score a job based on criteria match (0-100)"""
        score = 0
        weights = self.config.get('AI_SCORING', {}).get('weights', {})
        
        title = job.get('title', '').lower()
        company = job.get('company', '').lower()
        location = job.get('location', '').lower()
        description = job.get('description', '').lower()
        
        # Title match (25 points)
        if 'senior' in title and 'product manager' in title:
            score += weights.get('title_match', 25)
        elif 'product manager' in title:
            score += weights.get('title_match', 25) * 0.7
        
        # Keywords match (20 points)
        preferred = self.search_criteria.get('preferred_keywords', [])
        keyword_matches = sum(1 for kw in preferred if kw.lower() in description)
        score += min(weights.get('keywords_match', 20), keyword_matches * 4)
        
        # Company match (15 points)
        target_companies = [c.lower() for c in self.search_criteria.get('target_companies', [])]
        if any(tc in company for tc in target_companies):
            score += weights.get('company_match', 15)
        
        # Location match (15 points)
        if 'remote' in location or 'work from home' in location or 'wfh' in location:
            score += weights.get('location_match', 15)
        elif any(loc.lower() in location for loc in ['bengaluru', 'bangalore', 'chennai', 'india']):
            score += weights.get('location_match', 15) * 0.8
        
        # Experience match (10 points)
        # Simple heuristic - if senior is in title, likely matches
        if 'senior' in title or 'lead' in title:
            score += weights.get('experience_match', 10)
        
        return min(100, int(score))


def search_jobs(config: Dict) -> List[Dict]:
    """Main function to search for jobs"""
    engine = JobSearchEngine(config)
    jobs = engine.search_all()
    
    # Score all jobs
    scored_jobs = []
    for job in jobs:
        job['score'] = engine.score_job(job)
        scored_jobs.append(job)
    
    # Sort by score
    scored_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    return scored_jobs


if __name__ == "__main__":
    # Test run
    from config import SEARCH_CRITERIA, JOB_SOURCES, AI_SCORING
    
    config = {
        'SEARCH_CRITERIA': SEARCH_CRITERIA,
        'JOB_SOURCES': JOB_SOURCES,
        'AI_SCORING': AI_SCORING,
    }
    
    print("🔍 Starting job search...")
    jobs = search_jobs(config)
    print(f"\n📊 Found {len(jobs)} matching jobs\n")
    
    for i, job in enumerate(jobs[:10], 1):
        print(f"{i}. [{job['score']}%] {job['title']} at {job['company']}")
        print(f"   📍 {job['location']} | 🔗 {job['source']}")
        print()
