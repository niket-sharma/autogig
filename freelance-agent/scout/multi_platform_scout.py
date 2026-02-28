#!/usr/bin/env python3
"""
Multi-Platform Job Scout
Aggregates jobs from multiple sources: Upwork, HackerNews, etc.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict

# Import our scrapers
from hackernews_scraper import HackerNewsHiringScout
from upwork_real_scraper import UpworkRealScout


class MultiPlatformScout:
    """Aggregate jobs from multiple freelance platforms"""
    
    def __init__(self, data_dir="data", logs_dir="logs"):
        self.project_root = Path(__file__).parent.parent
        self.data_dir = self.project_root / data_dir
        self.logs_dir = self.project_root / logs_dir
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
        
        # Initialize scrapers
        self.upwork = UpworkRealScout(data_dir, logs_dir)
        self.hackernews = HackerNewsHiringScout(data_dir, logs_dir)
    
    def scout_all_platforms(self) -> List[Dict]:
        """Scrape all platforms and aggregate results"""
        
        print("🤖 MULTI-PLATFORM JOB SCOUT")
        print("=" * 70)
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        print()
        
        all_jobs = []
        
        # Platform 1: Upwork (RSS currently unavailable)
        print("📍 PLATFORM 1: UPWORK (checking availability...)")
        print("-" * 70)
        try:
            upwork_jobs = self.upwork.scout_all_queries(max_per_query=15)
            if upwork_jobs:
                all_jobs.extend(upwork_jobs)
                print(f"✅ Upwork: {len(upwork_jobs)} jobs\n")
            else:
                print(f"⚠️  Upwork RSS feed unavailable (may require API key)\n")
                print(f"   → Will implement browser automation fallback later\n")
        except Exception as e:
            print(f"⚠️  Upwork error: {e}\n")
        
        # Platform 2: HackerNews
        print("📍 PLATFORM 2: HACKERNEWS 'WHO'S HIRING'")
        print("-" * 70)
        try:
            hn_jobs = self.hackernews.scout_recent_hiring(months=2)
            all_jobs.extend(hn_jobs)
            print(f"✅ HackerNews: {len(hn_jobs)} jobs\n")
        except Exception as e:
            print(f"❌ HackerNews error: {e}\n")
        
        # Deduplicate across platforms (by link similarity)
        unique_jobs = self._deduplicate_jobs(all_jobs)
        
        print("=" * 70)
        print("📊 AGGREGATION SUMMARY")
        print("=" * 70)
        print(f"Total jobs scraped: {len(all_jobs)}")
        print(f"Unique jobs: {len(unique_jobs)}")
        print(f"Platforms: 2 (Upwork, HackerNews)")
        print()
        
        return unique_jobs
    
    def _deduplicate_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """Remove duplicate jobs across platforms"""
        
        seen_ids = set()
        seen_links = set()
        unique = []
        
        for job in jobs:
            job_id = job.get('id', '')
            job_link = job.get('link', '')
            
            # Check both ID and link
            if job_id not in seen_ids and job_link not in seen_links:
                seen_ids.add(job_id)
                seen_links.add(job_link)
                unique.append(job)
        
        return unique
    
    def save_jobs(self, jobs: List[Dict], filename: str = None):
        """Save aggregated jobs to JSON"""
        
        if filename is None:
            filename = f"all-jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
        
        filepath = self.data_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(jobs, f, indent=2)
        
        print(f"💾 Saved {len(jobs)} jobs to {filepath}")
        return filepath
    
    def generate_stats(self, jobs: List[Dict]) -> Dict:
        """Generate statistics about scraped jobs"""
        
        stats = {
            'total': len(jobs),
            'by_platform': {},
            'with_budget': 0,
            'remote': 0,
            'scraped_at': datetime.utcnow().isoformat(),
        }
        
        for job in jobs:
            # Count by platform
            source = job.get('source', 'unknown')
            stats['by_platform'][source] = stats['by_platform'].get(source, 0) + 1
            
            # Count jobs with budget info
            if job.get('budget', 'Not specified') != 'Not specified':
                stats['with_budget'] += 1
            
            # Count remote jobs
            location = job.get('location', '').lower()
            if 'remote' in location:
                stats['remote'] += 1
        
        return stats


def main():
    """Run multi-platform job scout"""
    
    scout = MultiPlatformScout()
    
    # Scrape all platforms
    jobs = scout.scout_all_platforms()
    
    if not jobs:
        print("❌ No jobs found from any platform!")
        return False
    
    # Save aggregated results
    filepath = scout.save_jobs(jobs)
    
    # Generate and display stats
    stats = scout.generate_stats(jobs)
    
    print("\n📈 STATISTICS")
    print("=" * 70)
    print(f"Total unique jobs: {stats['total']}")
    print(f"Jobs with budget info: {stats['with_budget']}")
    print(f"Remote jobs: {stats['remote']}")
    print("\nBy Platform:")
    for platform, count in stats['by_platform'].items():
        print(f"  • {platform.capitalize()}: {count}")
    
    # Save stats
    stats_file = scout.logs_dir / f"stats-{datetime.now().strftime('%Y-%m-%d')}.json"
    with open(stats_file, 'w') as f:
        json.dump(stats, f, indent=2)
    
    print(f"\n📊 Stats saved to: {stats_file}")
    print(f"\n✅ Multi-platform scouting complete!")
    print(f"📁 All jobs: {filepath}")
    print("\nNext: python scout/filters.py → Filter for small technical gigs")
    
    return True


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
