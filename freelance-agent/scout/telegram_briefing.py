#!/usr/bin/env python3
"""
Telegram Daily Briefing
Sends top job opportunities to Telegram via OpenClaw
"""

import json
import subprocess
from pathlib import Path
from datetime import datetime
from typing import List, Dict

class TelegramBriefing:
    """Send daily job briefings via OpenClaw message tool"""
    
    def __init__(self, data_dir="../data", max_jobs: int = 5):
        self.data_dir = Path(__file__).parent / data_dir
        self.max_jobs = max_jobs
    
    def format_job_message(self, job: Dict) -> str:
        """Format single job for Telegram"""
        msg = []
        msg.append(f"💼 **{job['title']}**")
        msg.append(f"💰 Budget: {job['budget']}")
        msg.append(f"⭐ Score: {job['quality_score']}/100")
        msg.append(f"🔗 {job['link']}")
        msg.append("")
        
        # Truncate description
        desc = job.get('description', '')[:200]
        if len(job.get('description', '')) > 200:
            desc += "..."
        msg.append(desc)
        
        return "\n".join(msg)
    
    def generate_briefing(self, jobs: List[Dict]) -> str:
        """Generate full daily briefing message"""
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        msg = []
        msg.append(f"🤖 **Freelance Scout Daily Briefing**")
        msg.append(f"📅 {today}")
        msg.append("")
        msg.append(f"Found {len(jobs)} high-quality opportunities")
        msg.append(f"Showing top {min(self.max_jobs, len(jobs))}:")
        msg.append("")
        msg.append("=" * 50)
        msg.append("")
        
        for i, job in enumerate(jobs[:self.max_jobs], 1):
            msg.append(f"**{i}.**")
            msg.append(self.format_job_message(job))
            msg.append("")
            msg.append("-" * 50)
            msg.append("")
        
        msg.append("Reply with job number to see full details or bid!")
        
        return "\n".join(msg)
    
    def send_via_openclaw(self, message: str, channel: str = "telegram") -> bool:
        """
        Send message via OpenClaw message tool
        
        Note: This assumes OpenClaw is running and telegram is configured.
        If not, save message to file for manual review.
        """
        
        # Try to use openclaw CLI to send message
        # This requires openclaw telegram integration to be set up
        
        try:
            # Placeholder: Use openclaw message send
            # In reality, you'd call OpenClaw's message API
            # For now, save to file
            
            output_path = self.data_dir.parent / "logs" / f"briefing-{datetime.now().strftime('%Y-%m-%d')}.txt"
            with open(output_path, 'w') as f:
                f.write(message)
            
            print(f"✅ Briefing saved to: {output_path}")
            print("\nTo send via Telegram, run:")
            print(f"  openclaw message send --channel telegram --message @{output_path}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending briefing: {e}")
            return False


def main():
    """Generate and send daily briefing"""
    from upwork_rss import UpworkRSSScout
    
    scout = UpworkRSSScout()
    briefing = TelegramBriefing(max_jobs=5)
    
    # Load today's filtered jobs
    today = datetime.now().strftime('%Y-%m-%d')
    filtered_file = f"filtered-{today}.json"
    
    print(f"📁 Loading filtered jobs from {filtered_file}...")
    jobs = scout.load_jobs(filtered_file)
    
    if not jobs:
        print("❌ No filtered jobs found. Run upwork_rss.py and filters.py first!")
        return
    
    # Generate briefing
    print("📝 Generating briefing...")
    message = briefing.generate_briefing(jobs)
    
    # Send/save briefing
    print("📤 Sending briefing...")
    briefing.send_via_openclaw(message)
    
    print("\n✅ Daily briefing complete!")


if __name__ == "__main__":
    main()
