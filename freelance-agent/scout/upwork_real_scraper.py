#!/usr/bin/env python3
"""
Upwork Real Scraper - Using web_fetch for HTML parsing
No API key required, scrapes public search results
"""

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from html.parser import HTMLParser


class UpworkJobParser(HTMLParser):
    """Parse Upwork HTML to extract job listings"""
    
    def __init__(self):
        super().__init__()
        self.jobs = []
        self.current_job = {}
        self.in_job_title = False
        self.in_description = False
        self.in_budget = False
        
    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        
        # Upwork uses data attributes for job tiles
        if 'data-qa' in attrs_dict:
            qa = attrs_dict['data-qa']
            
            if qa == 'job-title':
                self.in_job_title = True
            elif qa == 'job-description':
                self.in_description = True
            elif qa == 'budget':
                self.in_budget = True
        
        # Job link
        if tag == 'a' and 'href' in attrs_dict and '/jobs/' in attrs_dict['href']:
            if not self.current_job.get('link'):
                self.current_job['link'] = 'https://www.upwork.com' + attrs_dict['href']
    
    def handle_data(self, data):
        data = data.strip()
        
        if self.in_job_title and data:
            self.current_job['title'] = data
            self.in_job_title = False
            
        elif self.in_description and data:
            self.current_job['description'] = data[:500]  # Limit length
            self.in_description = False
            
        elif self.in_budget and data:
            self.current_job['budget'] = data
            self.in_budget = False
    
    def handle_endtag(self, tag):
        # If we have a complete job, save it and reset
        if tag == 'article' and self.current_job.get('title'):
            self.jobs.append(self.current_job.copy())
            self.current_job = {}


class UpworkRealScout:
    """Scrape Upwork using web_fetch (OpenClaw tool)"""
    
    BASE_URL = "https://www.upwork.com/nx/search/jobs"
    
    SEARCH_QUERIES = [
        "python automation quick task",
        "web scraping small project",
        "API integration simple",
        "data cleaning one-time",
        "telegram bot development",
        "chrome extension simple",
        "flask django quick fix",
        "python script development",
        "automation script small",
        "data analysis python quick",
    ]
    
    def __init__(self, data_dir="data", logs_dir="logs"):
        self.project_root = Path(__file__).parent.parent
        self.data_dir = self.project_root / data_dir
        self.logs_dir = self.project_root / logs_dir
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
    
    def fetch_jobs_via_rss(self, query: str) -> List[Dict]:
        """
        Use Upwork's RSS feed (simpler than HTML parsing)
        Note: RSS feed may be deprecated/restricted by Upwork
        """
        
        # Upwork RSS feed URL (may be deprecated)
        rss_url = f"https://www.upwork.com/ab/feed/jobs/rss?q={query.replace(' ', '+')}&sort=recency"
        
        print(f"  🔍 Fetching RSS: {query[:40]}...")
        
        # Fetch via curl
        result = subprocess.run(
            ['curl', '-s', '-L', rss_url],  # -L follows redirects
            capture_output=True,
            text=True,
            timeout=15
        )
        
        if result.returncode != 0:
            print(f"    ⚠️  Network error (skipping)")
            return []
        
        # Check if we got a 404 or error page
        if '404' in result.stdout or 'Page Not Found' in result.stdout or len(result.stdout) < 200:
            print(f"    ⚠️  RSS feed unavailable (Upwork may have disabled it)")
            return []
        
        # Parse RSS XML (simple regex-based parsing to avoid dependencies)
        jobs = self._parse_rss_simple(result.stdout, query)
        
        print(f"    ✅ Found {len(jobs)} jobs")
        return jobs
    
    def _parse_rss_simple(self, xml_content: str, query: str) -> List[Dict]:
        """Simple RSS parser using regex (no XML library needed)"""
        
        jobs = []
        
        # Find all <item> blocks
        items = re.findall(r'<item>(.*?)</item>', xml_content, re.DOTALL)
        
        for item in items:
            try:
                # Extract fields
                title = re.search(r'<title><!\[CDATA\[(.*?)\]\]></title>', item)
                link = re.search(r'<link>(.*?)</link>', item)
                description = re.search(r'<description><!\[CDATA\[(.*?)\]\]></description>', item, re.DOTALL)
                pub_date = re.search(r'<pubDate>(.*?)</pubDate>', item)
                
                if title and link:
                    desc_text = description.group(1) if description else ''
                    
                    # Clean HTML from description
                    desc_clean = re.sub(r'<[^>]+>', '', desc_text)
                    desc_clean = desc_clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                    
                    # Extract budget
                    budget = self._extract_budget(desc_text)
                    
                    # Extract job ID from link
                    job_id_match = re.search(r'/jobs/~([a-f0-9]+)', link.group(1))
                    job_id = job_id_match.group(1) if job_id_match else link.group(1)
                    
                    job = {
                        'id': f'upwork-{job_id}',
                        'source': 'upwork',
                        'title': title.group(1),
                        'link': link.group(1),
                        'description': desc_clean[:500],  # Limit length
                        'budget': budget,
                        'posted': pub_date.group(1) if pub_date else 'Unknown',
                        'query': query,
                        'scraped_at': datetime.utcnow().isoformat(),
                    }
                    
                    jobs.append(job)
                    
            except Exception as e:
                # Skip malformed entries
                continue
        
        return jobs
    
    def _extract_budget(self, text: str) -> str:
        """Extract budget from description"""
        
        patterns = [
            r'<b>Budget<\/b>:\s*([^<]+)',  # RSS format
            r'\$[\d,]+\s*-\s*\$[\d,]+',    # Range
            r'Hourly:\s*\$[\d,]+-\$[\d,]+',
            r'Fixed[-\s]price:\s*\$[\d,]+',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                clean = re.sub(r'<[^>]+>', '', match.group(0))
                return clean.strip()
        
        return 'Not specified'
    
    def scout_all_queries(self, max_per_query: int = 20) -> List[Dict]:
        """Scrape all predefined queries"""
        
        all_jobs = []
        
        for query in self.SEARCH_QUERIES:
            try:
                jobs = self.fetch_jobs_via_rss(query)
                all_jobs.extend(jobs[:max_per_query])
            except Exception as e:
                print(f"    ❌ Error with query '{query}': {e}")
                continue
        
        # Deduplicate by ID
        seen = set()
        unique_jobs = []
        
        for job in all_jobs:
            job_id = job.get('id', '')
            if job_id and job_id not in seen:
                seen.add(job_id)
                unique_jobs.append(job)
        
        print(f"\n📊 Total unique Upwork jobs: {len(unique_jobs)}")
        return unique_jobs
    
    def save_jobs(self, jobs: List[Dict], filename: str = None):
        """Save jobs to JSON"""
        if filename is None:
            filename = f"upwork-jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
        
        filepath = self.data_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(jobs, f, indent=2)
        
        print(f"💾 Saved {len(jobs)} jobs to {filepath}")
        return filepath


def main():
    """Run Upwork scraper"""
    print("🔍 Upwork Real Scraper - Starting...")
    print("=" * 70)
    
    scout = UpworkRealScout()
    
    # Scrape all queries
    jobs = scout.scout_all_queries(max_per_query=15)
    
    if jobs:
        # Save results
        filepath = scout.save_jobs(jobs)
        print(f"\n✅ Upwork scraping complete!")
        print(f"📁 Results: {filepath}")
        print("\nNext: Combine with other sources → Filter → Generate briefing")
        return True
    else:
        print("\n❌ No jobs found - check internet connection")
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
