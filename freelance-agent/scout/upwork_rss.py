#!/usr/bin/env python3
"""
Upwork Job Scout - RSS Feed Parser
Phase 1: No API key required, uses public RSS feed
"""

import feedparser
import json
from datetime import datetime
from pathlib import Path
import re
from typing import List, Dict

class UpworkRSSScout:
    """Scrape Upwork job feed via RSS (no auth required)"""
    
    BASE_URL = "https://www.upwork.com/ab/feed/jobs/rss"
    
    # Target job categories (expand as we learn)
    SEARCH_QUERIES = [
        "python automation",
        "web scraping",
        "API integration",
        "data analysis python",
        "flask django",
        "telegram bot",
        "chrome extension",
        "react frontend",
    ]
    
    def __init__(self, data_dir="../data", logs_dir="../logs"):
        self.data_dir = Path(__file__).parent / data_dir
        self.logs_dir = Path(__file__).parent / logs_dir
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
    def fetch_jobs(self, query: str, sort: str = "recency") -> List[Dict]:
        """Fetch jobs from Upwork RSS feed"""
        url = f"{self.BASE_URL}?q={query.replace(' ', '+')}&sort={sort}"
        
        try:
            feed = feedparser.parse(url)
            jobs = []
            
            for entry in feed.entries:
                job = self._parse_entry(entry, query)
                jobs.append(job)
                
            return jobs
        except Exception as e:
            print(f"Error fetching {query}: {e}")
            return []
    
    def _parse_entry(self, entry, query: str) -> Dict:
        """Parse RSS entry into structured job data"""
        
        # Extract budget from description (Upwork embeds it)
        description = entry.get('summary', '')
        budget = self._extract_budget(description)
        hourly_rate = self._extract_hourly_rate(description)
        
        return {
            "id": entry.get('id', ''),
            "title": entry.get('title', ''),
            "link": entry.get('link', ''),
            "published": entry.get('published', ''),
            "description": description,
            "budget": budget,
            "hourly_rate": hourly_rate,
            "query": query,
            "scraped_at": datetime.utcnow().isoformat(),
        }
    
    def _extract_budget(self, text: str) -> str:
        """Extract budget from job description"""
        # Patterns: "$500 - $1000", "Budget: $750"
        patterns = [
            r'\$[\d,]+\s*-\s*\$[\d,]+',  # Range
            r'Budget:\s*\$[\d,]+',        # Single
            r'\$[\d,]+',                  # Any dollar amount
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return "Unknown"
    
    def _extract_hourly_rate(self, text: str) -> str:
        """Extract hourly rate if mentioned"""
        pattern = r'\$[\d,]+\.?\d*\s*/\s*hr'
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(0) if match else "N/A"
    
    def scout_all_queries(self) -> List[Dict]:
        """Fetch jobs for all predefined queries"""
        all_jobs = []
        
        for query in self.SEARCH_QUERIES:
            print(f"Scouting: {query}...")
            jobs = self.fetch_jobs(query)
            all_jobs.extend(jobs)
            print(f"  → Found {len(jobs)} jobs")
        
        # Deduplicate by job ID
        seen = set()
        unique_jobs = []
        for job in all_jobs:
            if job['id'] not in seen:
                seen.add(job['id'])
                unique_jobs.append(job)
        
        print(f"\nTotal unique jobs: {len(unique_jobs)}")
        return unique_jobs
    
    def save_jobs(self, jobs: List[Dict], filename: str = None):
        """Save jobs to JSON file"""
        if filename is None:
            filename = f"jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
        
        filepath = self.data_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(jobs, f, indent=2)
        
        print(f"Saved {len(jobs)} jobs to {filepath}")
        return filepath
    
    def load_jobs(self, filename: str) -> List[Dict]:
        """Load jobs from JSON file"""
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return []
        
        with open(filepath, 'r') as f:
            return json.load(f)


def main():
    """Run job scouting"""
    scout = UpworkRSSScout()
    
    print("🔍 Upwork RSS Job Scout - Starting...")
    print("=" * 60)
    
    # Fetch all jobs
    jobs = scout.scout_all_queries()
    
    # Save to file
    filepath = scout.save_jobs(jobs)
    
    print("\n✅ Scouting complete!")
    print(f"📁 Results saved to: {filepath}")
    print("\nNext steps:")
    print("  1. Run: python scout/filters.py (filter quality jobs)")
    print("  2. Review: cat data/jobs-*.json | jq")


if __name__ == "__main__":
    main()
