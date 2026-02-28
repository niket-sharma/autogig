#!/usr/bin/env python3
"""
Job Quality Filters
Separate high-quality jobs from low-quality/spam
"""

import json
import re
from pathlib import Path
from typing import List, Dict
from datetime import datetime

class JobFilter:
    """Filter and score job opportunities"""
    
    # Keywords that indicate quick technical gigs
    GOOD_KEYWORDS = [
        "script", "scraping", "automation", "api", "bot", "integration",
        "data cleaning", "python", "quick task", "one-time", "simple",
        "fix", "debug", "csv", "json", "parse", "convert", "extract"
    ]
    
    # Red flags (avoid these)
    BAD_KEYWORDS = [
        "adult", "casino", "gambling", "crypto scam", "get rich quick",
        "mlm", "pyramid", "click farm", "fake reviews", "spam",
        "full-time", "ongoing maintenance", "long-term contract", "monthly retainer"
    ]
    
    # Quick gig indicators (positive for small jobs)
    QUICK_GIG_KEYWORDS = [
        "quick", "small task", "one-time", "simple", "straightforward",
        "few hours", "same day", "urgent need", "asap", "fast turnaround"
    ]
    
    # Complexity indicators (negative for small jobs)
    COMPLEX_KEYWORDS = [
        "full-stack", "enterprise", "scalable", "production-grade",
        "ongoing", "maintenance", "long-term", "monthly", "retainer"
    ]
    
    # Vague/low-effort descriptions
    VAGUE_PATTERNS = [
        r"^.{0,50}$",  # Too short (< 50 chars)
        r"make it pop",
        r"low budget high quality",
    ]
    
    def __init__(self, min_budget: int = 100, max_budget: int = 2000, min_score: int = 50):
        """
        Args:
            min_budget: Minimum for serious clients (default $100)
            max_budget: Maximum for quick gigs (default $2000) - above this is likely complex
            min_score: Quality threshold
        """
        self.min_budget = min_budget
        self.max_budget = max_budget
        self.min_score = min_score
    
    def filter_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Filter and score all jobs"""
        filtered = []
        
        for job in jobs:
            score = self._score_job(job)
            job['quality_score'] = score
            job['pass_filter'] = score >= self.min_score
            
            if job['pass_filter']:
                filtered.append(job)
        
        # Sort by score (highest first)
        filtered.sort(key=lambda x: x['quality_score'], reverse=True)
        
        return filtered
    
    def _score_job(self, job: Dict) -> int:
        """Calculate quality score (0-100)"""
        score = 50  # Start at neutral
        
        # Budget scoring (sweet spot for small gigs: $100-$1000)
        budget = self._parse_budget(job.get('budget', ''))
        if budget:
            if 200 <= budget <= 1000:
                score += 20  # Perfect range for quick technical gigs
            elif 100 <= budget < 200:
                score += 10  # Acceptable for very quick tasks
            elif 1000 < budget <= 2000:
                score += 5   # Still doable, slightly more complex
            elif budget > 2000:
                score -= 10  # Likely too complex for quick automation
            elif budget < 100:
                score -= 20  # Too low, likely spam or not worth it
        
        # Description quality
        desc = job.get('description', '').lower()
        title = job.get('title', '').lower()
        
        # Technical keywords (what we can do)
        for keyword in self.GOOD_KEYWORDS:
            if keyword in desc or keyword in title:
                score += 2
        
        # Quick gig indicators (good for small jobs!)
        for keyword in self.QUICK_GIG_KEYWORDS:
            if keyword in desc or keyword in title:
                score += 5  # We want quick gigs!
        
        # Complexity indicators (avoid for automated agent)
        for keyword in self.COMPLEX_KEYWORDS:
            if keyword in desc or keyword in title:
                score -= 15  # Too complex for quick automation
        
        # Negative keywords (disqualify)
        for keyword in self.BAD_KEYWORDS:
            if keyword in desc or keyword in title:
                score -= 50  # Instant fail
        
        # Vague descriptions
        for pattern in self.VAGUE_PATTERNS:
            if re.search(pattern, desc, re.IGNORECASE):
                score -= 10
        
        # Description length (more detail = better)
        desc_len = len(desc)
        if desc_len > 500:
            score += 10
        elif desc_len > 200:
            score += 5
        elif desc_len < 100:
            score -= 10
        
        # Cap score at 0-100
        return max(0, min(100, score))
    
    def _parse_budget(self, budget_str: str) -> int:
        """Extract numeric budget from string"""
        # Remove $ and commas
        budget_str = budget_str.replace('$', '').replace(',', '')
        
        # Handle ranges: "$500 - $1000" → take minimum
        if '-' in budget_str:
            parts = budget_str.split('-')
            try:
                return int(parts[0].strip())
            except:
                return 0
        
        # Single value
        try:
            return int(re.search(r'\d+', budget_str).group(0))
        except:
            return 0
    
    def generate_report(self, all_jobs: List[Dict], filtered_jobs: List[Dict]) -> str:
        """Generate human-readable summary"""
        
        report = []
        report.append("=" * 70)
        report.append("📊 JOB QUALITY REPORT")
        report.append("=" * 70)
        report.append(f"Total jobs scraped: {len(all_jobs)}")
        report.append(f"High-quality matches: {len(filtered_jobs)}")
        report.append(f"Filter rate: {len(filtered_jobs)/len(all_jobs)*100:.1f}%")
        report.append("")
        
        if filtered_jobs:
            report.append("🎯 TOP 10 OPPORTUNITIES:")
            report.append("-" * 70)
            
            for i, job in enumerate(filtered_jobs[:10], 1):
                report.append(f"\n{i}. {job['title']}")
                report.append(f"   Score: {job['quality_score']} | Budget: {job['budget']}")
                report.append(f"   Link: {job['link']}")
        
        return "\n".join(report)


def main():
    """Filter today's scraped jobs"""
    from upwork_rss import UpworkRSSScout
    
    scout = UpworkRSSScout()
    
    # Load today's jobs
    today = datetime.now().strftime('%Y-%m-%d')
    filename = f"jobs-{today}.json"
    
    print(f"📁 Loading {filename}...")
    jobs = scout.load_jobs(filename)
    
    if not jobs:
        print("❌ No jobs found. Run upwork_rss.py first!")
        return
    
    # Filter
    print("🔍 Filtering jobs...")
    filter_engine = JobFilter(min_budget=500, min_score=60)
    filtered = filter_engine.filter_jobs(jobs)
    
    # Save filtered results
    filtered_filename = f"filtered-{today}.json"
    scout.save_jobs(filtered, filtered_filename)
    
    # Generate report
    report = filter_engine.generate_report(jobs, filtered)
    print("\n" + report)
    
    # Save report
    report_path = scout.logs_dir / f"report-{today}.txt"
    with open(report_path, 'w') as f:
        f.write(report)
    
    print(f"\n📄 Report saved to: {report_path}")


if __name__ == "__main__":
    main()
