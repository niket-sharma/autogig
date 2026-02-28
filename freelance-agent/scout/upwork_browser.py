#!/usr/bin/env python3
"""
Upwork Job Scout - Browser Automation
Uses Playwright to scrape Upwork job search directly
No API key required!
"""

import json
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from playwright.async_api import async_playwright
import re


class UpworkBrowserScout:
    """Scrape Upwork via browser automation"""
    
    BASE_URL = "https://www.upwork.com/nx/search/jobs"
    
    # Target keywords for job search
    SEARCH_QUERIES = [
        "python automation",
        "web scraping",
        "API integration", 
        "data analysis",
        "flask django",
        "telegram bot",
        "chrome extension",
    ]
    
    def __init__(self, data_dir="../data", logs_dir="../logs", headless=True):
        self.data_dir = Path(__file__).parent / data_dir
        self.logs_dir = Path(__file__).parent / logs_dir
        self.headless = headless
        self.data_dir.mkdir(exist_ok=True)
        self.logs_dir.mkdir(exist_ok=True)
    
    async def scrape_jobs(self, query: str, max_jobs: int = 20) -> List[Dict]:
        """Scrape jobs for a single query using Playwright"""
        
        jobs = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = await context.new_page()
            
            try:
                # Build search URL
                search_url = f"{self.BASE_URL}/?q={query.replace(' ', '%20')}&sort=recency"
                print(f"  Navigating to: {search_url[:80]}...")
                
                await page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
                
                # Wait for job listings to load
                await page.wait_for_timeout(3000)  # Give dynamic content time to load
                
                # Extract job cards
                # Upwork uses various selectors, try multiple approaches
                job_cards = await page.query_selector_all('article[data-test="job-tile"]')
                
                if not job_cards:
                    # Try alternative selector
                    job_cards = await page.query_selector_all('section[data-test="JobTile"]')
                
                if not job_cards:
                    # Try generic article tags
                    job_cards = await page.query_selector_all('article')
                
                print(f"  Found {len(job_cards)} job cards")
                
                for card in job_cards[:max_jobs]:
                    try:
                        job = await self._extract_job_data(card, query, page)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"  ⚠️  Error parsing job card: {e}")
                        continue
                
            except Exception as e:
                print(f"  ❌ Error scraping {query}: {e}")
            
            finally:
                await browser.close()
        
        return jobs
    
    async def _extract_job_data(self, card, query: str, page) -> Dict:
        """Extract job details from a card element"""
        
        job = {
            "query": query,
            "scraped_at": datetime.utcnow().isoformat(),
        }
        
        # Title & Link
        title_elem = await card.query_selector('a[data-test="job-title-link"], h2 a, h3 a, a[href*="/jobs/"]')
        if title_elem:
            job['title'] = (await title_elem.inner_text()).strip()
            job['link'] = await title_elem.get_attribute('href')
            if job['link'] and not job['link'].startswith('http'):
                job['link'] = 'https://www.upwork.com' + job['link']
            # Extract job ID from URL
            match = re.search(r'/jobs/[^/]+/~([a-f0-9]+)', job.get('link', ''))
            job['id'] = match.group(1) if match else job.get('link', '')
        else:
            return None
        
        # Description
        desc_elem = await card.query_selector('[data-test="job-description"], .air3-line-clamp, p')
        if desc_elem:
            job['description'] = (await desc_elem.inner_text()).strip()
        else:
            job['description'] = ""
        
        # Budget
        budget_elem = await card.query_selector('[data-test="budget"], .air3-token-value, span:has-text("$")')
        if budget_elem:
            budget_text = await budget_elem.inner_text()
            job['budget'] = self._clean_budget(budget_text)
        else:
            job['budget'] = "Not specified"
        
        # Posted time
        time_elem = await card.query_selector('[data-test="posted-on"], time, span:has-text("ago")')
        if time_elem:
            job['posted'] = (await time_elem.inner_text()).strip()
        else:
            job['posted'] = "Unknown"
        
        return job
    
    def _clean_budget(self, text: str) -> str:
        """Clean budget text"""
        # Remove extra whitespace
        text = ' '.join(text.split())
        return text
    
    async def scout_all_queries(self, max_jobs_per_query: int = 20) -> List[Dict]:
        """Scrape all search queries"""
        all_jobs = []
        
        for query in self.SEARCH_QUERIES:
            print(f"🔍 Scouting: {query}...")
            jobs = await self.scrape_jobs(query, max_jobs_per_query)
            all_jobs.extend(jobs)
            print(f"  ✅ Found {len(jobs)} jobs\n")
            
            # Be respectful - small delay between queries
            await asyncio.sleep(2)
        
        # Deduplicate by ID
        seen = set()
        unique_jobs = []
        for job in all_jobs:
            job_id = job.get('id', '')
            if job_id and job_id not in seen:
                seen.add(job_id)
                unique_jobs.append(job)
        
        print(f"📊 Total unique jobs: {len(unique_jobs)}")
        return unique_jobs
    
    def save_jobs(self, jobs: List[Dict], filename: str = None):
        """Save jobs to JSON"""
        if filename is None:
            filename = f"jobs-{datetime.now().strftime('%Y-%m-%d')}.json"
        
        filepath = self.data_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(jobs, f, indent=2)
        
        print(f"💾 Saved {len(jobs)} jobs to {filepath}")
        return filepath
    
    def load_jobs(self, filename: str) -> List[Dict]:
        """Load jobs from JSON"""
        filepath = self.data_dir / filename
        
        if not filepath.exists():
            return []
        
        with open(filepath, 'r') as f:
            return json.load(f)


async def main():
    """Run job scouting"""
    scout = UpworkBrowserScout(headless=True)
    
    print("🤖 Upwork Browser Scout - Starting...")
    print("=" * 70)
    
    # Scrape all queries
    jobs = await scout.scout_all_queries(max_jobs_per_query=15)
    
    if jobs:
        # Save results
        filepath = scout.save_jobs(jobs)
        print(f"\n✅ Scouting complete! Results: {filepath}")
    else:
        print("\n❌ No jobs found!")
        return False
    
    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
