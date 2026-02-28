#!/usr/bin/env python3
"""
HackerNews "Who's Hiring" Scraper
Scrapes monthly hiring threads for freelance/contract opportunities
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict
import subprocess


class HackerNewsHiringScout:
    """Scrape HackerNews 'Who's Hiring' threads for contract work"""
    
    # HN Algolia API - more reliable than scraping HTML
    ALGOLIA_API = "https://hn.algolia.com/api/v1"
    
    # Keywords that indicate contract/freelance work
    FREELANCE_KEYWORDS = [
        'freelance', 'contract', 'contractor', 'consulting', 'consultant',
        'project-based', 'short-term', 'gig', 'hourly', 'temporary',
        'part-time', 'independent', 'remote contract'
    ]
    
    # Tech stack we can handle
    TECH_KEYWORDS = [
        'python', 'javascript', 'react', 'node.js', 'flask', 'django',
        'api', 'automation', 'scraping', 'data analysis', 'ml',
        'bot', 'telegram', 'discord', 'chrome extension'
    ]
    
    def __init__(self, data_dir="data", logs_dir="logs"):
        self.project_root = Path(__file__).parent.parent
        self.data_dir = self.project_root / data_dir
        self.logs_dir = self.project_root / logs_dir
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
    
    def fetch_hiring_threads(self, num_months: int = 2) -> List[Dict]:
        """Find recent 'Who's Hiring' threads"""
        
        search_url = f"{self.ALGOLIA_API}/search?query=who%20is%20hiring&tags=story&hitsPerPage={num_months}"
        
        # Use OpenClaw's web_fetch (we'll call it via subprocess for now)
        # For direct Python, we'd use requests but keeping dependencies minimal
        
        print(f"🔍 Searching for recent 'Who's Hiring' threads...")
        
        # Fetch via curl (lightweight, no extra dependencies)
        result = subprocess.run(
            ['curl', '-s', search_url],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"❌ Error fetching threads: {result.stderr}")
            return []
        
        try:
            data = json.loads(result.stdout)
            threads = []
            
            for hit in data.get('hits', []):
                title = hit.get('title', '').lower()
                
                # Filter for "Ask HN: Who is hiring" posts
                if 'who is hiring' in title or "who's hiring" in title:
                    threads.append({
                        'id': hit.get('objectID'),
                        'title': hit.get('title'),
                        'url': f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                        'points': hit.get('points', 0),
                        'num_comments': hit.get('num_comments', 0),
                        'created_at': hit.get('created_at'),
                    })
            
            print(f"  ✅ Found {len(threads)} hiring threads")
            return threads[:num_months]  # Most recent N
            
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing JSON: {e}")
            return []
    
    def fetch_thread_comments(self, thread_id: str) -> List[Dict]:
        """Fetch all comments from a hiring thread"""
        
        url = f"{self.ALGOLIA_API}/items/{thread_id}"
        
        print(f"  📥 Fetching comments from thread {thread_id}...")
        
        result = subprocess.run(
            ['curl', '-s', url],
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            return []
        
        try:
            data = json.loads(result.stdout)
            comments = data.get('children', [])
            
            print(f"    → {len(comments)} top-level comments")
            return comments
            
        except json.JSONDecodeError:
            return []
    
    def parse_job_posting(self, comment: Dict) -> Dict | None:
        """Parse a comment to extract job details"""
        
        text = comment.get('text', '')
        
        if not text or len(text) < 50:
            return None
        
        # Check if it's a freelance/contract opportunity
        is_freelance = any(kw in text.lower() for kw in self.FREELANCE_KEYWORDS)
        
        # Check if it matches our tech stack
        has_relevant_tech = any(kw in text.lower() for kw in self.TECH_KEYWORDS)
        
        # Extract key info
        title = self._extract_title(text)
        location = self._extract_location(text)
        budget = self._extract_budget(text)
        
        return {
            'id': f"hn-{comment.get('id')}",
            'source': 'hackernews',
            'title': title or 'HN Hiring Post',
            'description': self._clean_html(text),
            'link': f"https://news.ycombinator.com/item?id={comment.get('id')}",
            'location': location,
            'budget': budget,
            'posted': comment.get('created_at'),
            'is_freelance': is_freelance,
            'has_relevant_tech': has_relevant_tech,
            'scraped_at': datetime.utcnow().isoformat(),
        }
    
    def _extract_title(self, text: str) -> str:
        """Try to extract job title from text"""
        
        # Common patterns: "Company X | Role | Location"
        patterns = [
            r'^([^|]+)\|',  # Before first pipe
            r'hiring:?\s*(.+?)(?:\||$)',  # After "hiring:"
            r'looking for:?\s*(.+?)(?:\.|$)',  # After "looking for"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                return match.group(1).strip()[:100]
        
        # Fallback: first 100 chars
        return self._clean_html(text)[:100]
    
    def _extract_location(self, text: str) -> str:
        """Extract location info"""
        
        if 'remote' in text.lower():
            return 'Remote'
        
        # Common patterns
        patterns = [
            r'location:?\s*([^\n|]+)',
            r'\|\s*([A-Z][a-z]+(?:,?\s+[A-Z]{2})?)\s*(?:\||$)',  # | City, ST |
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return 'Unknown'
    
    def _extract_budget(self, text: str) -> str:
        """Extract budget/rate if mentioned"""
        
        patterns = [
            r'\$[\d,]+\s*-\s*\$[\d,]+',  # $X - $Y
            r'\$[\d,]+k?',  # $X or $Xk
            r'[\d,]+\s*(?:USD|EUR|GBP)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        
        return 'Not specified'
    
    def _clean_html(self, text: str) -> str:
        """Remove HTML tags and clean text"""
        
        # Basic HTML tag removal
        text = re.sub(r'<[^>]+>', '', text)
        
        # Decode common entities
        text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        text = text.replace('&#x27;', "'").replace('&quot;', '"')
        
        # Collapse whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def scout_recent_hiring(self, months: int = 2) -> List[Dict]:
        """Main method: scrape recent HN hiring threads"""
        
        print("🔍 HackerNews 'Who's Hiring' Scout")
        print("=" * 70)
        
        # Step 1: Find recent threads
        threads = self.fetch_hiring_threads(num_months=months)
        
        if not threads:
            print("❌ No hiring threads found")
            return []
        
        # Step 2: Scrape all comments
        all_jobs = []
        
        for thread in threads:
            print(f"\n📖 Thread: {thread['title']}")
            comments = self.fetch_thread_comments(thread['id'])
            
            # Parse each top-level comment as a job posting
            for comment in comments:
                job = self.parse_job_posting(comment)
                if job:
                    all_jobs.append(job)
        
        print(f"\n📊 Total job postings scraped: {len(all_jobs)}")
        
        # Step 3: Filter for freelance + relevant tech
        relevant_jobs = [
            job for job in all_jobs 
            if job['is_freelance'] or job['has_relevant_tech']
        ]
        
        print(f"📊 Relevant opportunities: {len(relevant_jobs)}")
        
        return relevant_jobs
    
    def save_jobs(self, jobs: List[Dict], filename: str = None):
        """Save jobs to JSON"""
        if filename is None:
            filename = f"hn-jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
        
        filepath = self.data_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(jobs, f, indent=2)
        
        print(f"\n💾 Saved {len(jobs)} jobs to {filepath}")
        return filepath


def main():
    """Run HN job scraper"""
    scout = HackerNewsHiringScout()
    
    # Scrape recent threads
    jobs = scout.scout_recent_hiring(months=2)
    
    if jobs:
        # Save results
        filepath = scout.save_jobs(jobs)
        print(f"\n✅ HackerNews scraping complete!")
        print(f"📁 Results: {filepath}")
        print("\nNext: python scout/filters.py (filter quality matches)")
        return True
    else:
        print("\n❌ No jobs found")
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
