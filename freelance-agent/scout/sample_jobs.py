#!/usr/bin/env python3
"""
Generate realistic sample jobs for testing filters
Mix of good, bad, and perfect gigs
"""

import json
from datetime import datetime
from pathlib import Path

SAMPLE_JOBS = [
    # PERFECT GIGS (should score high)
    {
        "id": "sample-perfect-1",
        "title": "Web Scraping - Extract Product Data from E-commerce Site",
        "link": "https://www.upwork.com/jobs/sample1",
        "description": "Need Python script to scrape 500 products from specific e-commerce site. Extract name, price, SKU, image URL. Deliver as CSV. Simple table structure, no JavaScript rendering. Quick task, 1-2 days max.",
        "budget": "$200",
        "posted": "2 hours ago",
        "query": "web scraping",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-perfect-2",
        "title": "Simple Telegram Reminder Bot",
        "link": "https://www.upwork.com/jobs/sample2",
        "description": "Build simple Telegram bot for reminders. Users send /remind command with time and message. Bot sends reminder at scheduled time. Store in SQLite. Deploy on Heroku. Clear requirements, 3-day timeline.",
        "budget": "$350",
        "posted": "5 hours ago",
        "query": "telegram bot",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-perfect-3",
        "title": "Clean and Dedupe Contact List (10K records)",
        "link": "https://www.upwork.com/jobs/sample3",
        "description": "Have CSV with 10,000 contact records. Need quick script to remove duplicates based on email, standardize phone numbers, and fill missing fields. Straightforward data cleaning task. Same-day delivery if possible.",
        "budget": "$150",
        "posted": "1 hour ago",
        "query": "data cleaning",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-perfect-4",
        "title": "Python Script to Automate Invoice Generation",
        "link": "https://www.upwork.com/jobs/sample4",
        "description": "Need simple Python automation script to read data from Google Sheets and generate PDF invoices. Template provided. Quick task, should take a few hours for experienced developer.",
        "budget": "$250",
        "posted": "3 hours ago",
        "query": "python automation",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    
    # GOOD GIGS (should score decent)
    {
        "id": "sample-good-1",
        "title": "API Integration - Connect Stripe to Database",
        "link": "https://www.upwork.com/jobs/sample5",
        "description": "Need to integrate Stripe webhooks with our PostgreSQL database. Store payment events. Python preferred. Documentation provided.",
        "budget": "$400 - $600",
        "posted": "1 day ago",
        "query": "API integration",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-good-2",
        "title": "Chrome Extension - Auto-fill Forms",
        "link": "https://www.upwork.com/jobs/sample6",
        "description": "Build Chrome extension to auto-fill form fields from stored data. Simple UI, localStorage for data. 5-7 days.",
        "budget": "$500",
        "posted": "6 hours ago",
        "query": "chrome extension",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    
    # MEDIOCRE (borderline)
    {
        "id": "sample-mediocre-1",
        "title": "Fix Python Script Bug",
        "link": "https://www.upwork.com/jobs/sample7",
        "description": "Have Python script that's throwing errors. Need someone to debug and fix. Code is a bit messy but should be quick for experienced dev.",
        "budget": "$100 - $150",
        "posted": "2 days ago",
        "query": "python fix",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    
    # BAD GIGS (should score low)
    {
        "id": "sample-bad-1",
        "title": "Full-Stack Developer for Long-Term Project",
        "link": "https://www.upwork.com/jobs/sample8",
        "description": "Looking for full-stack developer for ongoing maintenance of our web application. Monthly retainer, 20+ hours/week. Long-term commitment required.",
        "budget": "$1500/month",
        "posted": "1 day ago",
        "query": "python automation",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-bad-2",
        "title": "Build Enterprise-Grade Microservices Platform",
        "link": "https://www.upwork.com/jobs/sample9",
        "description": "Need scalable microservices architecture for e-commerce platform. Production-grade code, Docker, Kubernetes, CI/CD pipeline. Full-stack with React frontend.",
        "budget": "$800",
        "posted": "3 hours ago",
        "query": "API integration",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-bad-3",
        "title": "Need Python Developer ASAP Low Budget",
        "link": "https://www.upwork.com/jobs/sample10",
        "description": "Need help with Python project. Let's discuss details. Quick turnaround needed.",
        "budget": "$50",
        "posted": "8 hours ago",
        "query": "python script",
        "scraped_at": datetime.utcnow().isoformat(),
    },
    {
        "id": "sample-bad-4",
        "title": "Various Python Tasks on Ongoing Basis",
        "link": "https://www.upwork.com/jobs/sample11",
        "description": "Looking for Python developer for various tasks as needed. Ongoing maintenance and feature additions. Will discuss requirements weekly.",
        "budget": "Not specified",
        "posted": "2 days ago",
        "query": "python automation",
        "scraped_at": datetime.utcnow().isoformat(),
    },
]


def generate_sample_jobs(output_path: str = None):
    """Generate sample jobs JSON for testing"""
    if output_path is None:
        project_root = Path(__file__).parent.parent
        output_path = project_root / "data" / f"jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
    
    output_path = Path(output_path)
    output_path.parent.mkdir(exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(SAMPLE_JOBS, f, indent=2)
    
    print(f"✅ Generated {len(SAMPLE_JOBS)} sample jobs")
    print(f"📁 Saved to: {output_path}")
    print()
    print("Job breakdown:")
    print(f"  - Perfect gigs: 4")
    print(f"  - Good gigs: 2")
    print(f"  - Mediocre: 1")
    print(f"  - Bad gigs: 4")
    print()
    print("Next: Run filters with these samples")
    print("  python run_scout.py")
    
    return output_path


if __name__ == "__main__":
    generate_sample_jobs()
