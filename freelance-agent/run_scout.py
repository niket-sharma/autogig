#!/usr/bin/env python3
"""
Main Scout Runner
Orchestrates the full job discovery pipeline
"""

import sys
from pathlib import Path
from datetime import datetime

# Add scout directory to path
sys.path.insert(0, str(Path(__file__).parent / "scout"))

from scout.multi_platform_scout import MultiPlatformScout
from scout.filters import JobFilter
from scout.telegram_briefing import TelegramBriefing


def run_full_pipeline():
    """Run the complete job scouting pipeline"""
    
    print("🤖 FREELANCE AGENT - JOB SCOUT (MULTI-PLATFORM)")
    print("=" * 70)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()
    
    # Step 1: Scout jobs from all platforms
    print("🔍 STEP 1: Scouting jobs (Upwork + HackerNews)...")
    print("-" * 70)
    scout = MultiPlatformScout()
    jobs = scout.scout_all_platforms()
    
    if not jobs:
        print("❌ No jobs found! Check your internet connection.")
        return False
    
    # Save raw jobs
    raw_file = scout.save_jobs(jobs)
    print()
    
    # Step 2: Filter quality jobs
    print("🔍 STEP 2: Filtering for small technical gigs...")
    print("-" * 70)
    filter_engine = JobFilter(min_budget=100, max_budget=2000, min_score=50)
    filtered_jobs = filter_engine.filter_jobs(jobs)
    
    # Save filtered jobs
    today = datetime.now().strftime('%Y-%m-%d')
    filtered_file = scout.save_jobs(filtered_jobs, f"filtered-{today}.json")
    
    # Generate report
    report = filter_engine.generate_report(jobs, filtered_jobs)
    print(report)
    print()
    
    # Save report
    report_path = scout.logs_dir / f"report-{today}.txt"
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"📄 Report saved to: {report_path}")
    print()
    
    # Step 3: Generate briefing
    print("📝 STEP 3: Generating daily briefing...")
    print("-" * 70)
    briefing = TelegramBriefing(max_jobs=5)
    message = briefing.generate_briefing(filtered_jobs)
    briefing.send_via_openclaw(message)
    print()
    
    # Summary
    print("=" * 70)
    print("✅ PIPELINE COMPLETE")
    print("=" * 70)
    print(f"Total jobs scraped: {len(jobs)}")
    print(f"Quality matches: {len(filtered_jobs)}")
    print(f"Top opportunities saved to: {filtered_file}")
    print()
    print("📊 Next steps:")
    print("  1. Review top jobs in Telegram briefing")
    print("  2. Pick 2-3 to bid on manually (build portfolio)")
    print("  3. Once proven, enable auto-bidding (Phase 2)")
    print()
    
    return True


if __name__ == "__main__":
    success = run_full_pipeline()
    sys.exit(0 if success else 1)
