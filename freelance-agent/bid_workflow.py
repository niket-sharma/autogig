#!/usr/bin/env python3
"""
Bid Workflow - End-to-End Proposal Generation & Submission
Integrates: Job selection → Proposal generation → (Manual/Auto) submission
"""

import sys
import json
from pathlib import Path
from datetime import datetime

# Add scout directory to path
sys.path.insert(0, str(Path(__file__).parent / "scout"))
sys.path.insert(0, str(Path(__file__).parent / "proposals"))

from proposals.proposal_generator import ProposalGenerator


class BidWorkflow:
    """End-to-end bidding workflow"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.data_dir = self.project_root / "data"
        self.proposals_dir = self.project_root / "proposals"
        self.logs_dir = self.project_root / "logs"
        
        # Initialize proposal generator
        self.proposal_gen = ProposalGenerator()
    
    def load_latest_filtered_jobs(self) -> list:
        """Load most recent filtered jobs"""
        
        # Find latest filtered-*.json file
        filtered_files = sorted(self.data_dir.glob("filtered-*.json"), reverse=True)
        
        if not filtered_files:
            print("❌ No filtered jobs found. Run ./run_scout.py first!")
            return []
        
        latest_file = filtered_files[0]
        print(f"📂 Loading jobs from: {latest_file.name}")
        
        with open(latest_file, 'r') as f:
            jobs = json.load(f)
        
        return jobs
    
    def select_top_jobs(self, jobs: list, count: int = 5) -> list:
        """Select top N jobs by score"""
        
        # Sort by score (already filtered, but re-sort)
        sorted_jobs = sorted(jobs, key=lambda x: x.get('score', 0), reverse=True)
        
        return sorted_jobs[:count]
    
    def display_job_list(self, jobs: list):
        """Display jobs for selection"""
        
        print("\n" + "=" * 70)
        print("🎯 TOP JOB OPPORTUNITIES")
        print("=" * 70)
        
        for i, job in enumerate(jobs, 1):
            print(f"\n{i}. {job.get('title', 'Untitled')[:60]}")
            print(f"   💰 Budget: {job.get('budget', 'Not specified')}")
            print(f"   ⭐ Score: {job.get('score', 0)}/100")
            print(f"   🔗 {job.get('link', '')[:60]}...")
            
            # Show snippet of description
            desc = job.get('description', '')[:150]
            print(f"   📝 {desc}...")
        
        print("\n" + "=" * 70)
    
    def generate_proposals_for_jobs(self, jobs: list) -> dict:
        """Generate proposals for selected jobs"""
        
        proposals = {}
        
        print("\n📝 Generating proposals...")
        print("-" * 70)
        
        for i, job in enumerate(jobs, 1):
            job_id = job.get('id', f'job-{i}')
            
            print(f"\n{i}. {job.get('title', '')[:50]}...")
            
            # Generate proposal
            proposal = self.proposal_gen.generate_proposal(job)
            proposals[job_id] = {
                'job': job,
                'proposal': proposal,
                'generated_at': datetime.now().isoformat(),
            }
            
            # Save to file
            self.proposal_gen.save_proposal(job_id, proposal)
            
            print(f"   ✅ Proposal generated ({len(proposal)} chars)")
        
        return proposals
    
    def display_proposal(self, job: dict, proposal: str):
        """Display a single proposal"""
        
        print("\n" + "=" * 70)
        print(f"📄 PROPOSAL FOR: {job.get('title', '')[:50]}")
        print("=" * 70)
        print(proposal)
        print("=" * 70)
    
    def interactive_bid_mode(self):
        """Interactive mode: select jobs and generate proposals"""
        
        print("🤖 FREELANCE AGENT - BID WORKFLOW")
        print("=" * 70)
        print()
        
        # Load jobs
        jobs = self.load_latest_filtered_jobs()
        
        if not jobs:
            return
        
        # Select top jobs
        top_jobs = self.select_top_jobs(jobs, count=10)
        
        # Display options
        self.display_job_list(top_jobs)
        
        # Interactive selection
        print("\n💡 Options:")
        print("  1. Generate proposals for top 5 jobs")
        print("  2. Generate proposal for specific job (enter number)")
        print("  3. Auto-generate for all top 10")
        print("  4. Exit")
        print()
        
        choice = input("Enter choice (1-4): ").strip()
        
        if choice == '1':
            # Top 5
            selected = top_jobs[:5]
            proposals = self.generate_proposals_for_jobs(selected)
            
            print(f"\n✅ Generated {len(proposals)} proposals!")
            print(f"📁 Saved to: {self.proposals_dir}/")
            
            # Display first one as example
            if proposals:
                first_job_id = list(proposals.keys())[0]
                first = proposals[first_job_id]
                self.display_proposal(first['job'], first['proposal'])
            
        elif choice == '2':
            # Specific job
            job_num = int(input("Enter job number (1-10): ")) - 1
            
            if 0 <= job_num < len(top_jobs):
                job = top_jobs[job_num]
                proposal = self.proposal_gen.generate_proposal(job)
                
                self.display_proposal(job, proposal)
                
                # Save
                job_id = job.get('id', f'job-{job_num}')
                self.proposal_gen.save_proposal(job_id, proposal)
                
                print(f"\n✅ Proposal saved!")
            else:
                print("❌ Invalid job number")
        
        elif choice == '3':
            # All top 10
            proposals = self.generate_proposals_for_jobs(top_jobs)
            
            print(f"\n✅ Generated {len(proposals)} proposals!")
            print(f"📁 Saved to: {self.proposals_dir}/")
        
        else:
            print("👋 Exiting...")
    
    def auto_bid_mode(self, max_bids: int = 3):
        """Automatic mode: Generate proposals for top N jobs"""
        
        print("🤖 AUTO-BID MODE (Supervised)")
        print("=" * 70)
        print(f"Generating proposals for top {max_bids} jobs...")
        print()
        
        # Load jobs
        jobs = self.load_latest_filtered_jobs()
        
        if not jobs:
            return
        
        # Select top jobs
        top_jobs = self.select_top_jobs(jobs, count=max_bids)
        
        # Generate proposals
        proposals = self.generate_proposals_for_jobs(top_jobs)
        
        # Save summary
        summary = {
            'generated_at': datetime.now().isoformat(),
            'total_proposals': len(proposals),
            'jobs': [
                {
                    'id': job_id,
                    'title': data['job'].get('title'),
                    'budget': data['job'].get('budget'),
                    'score': data['job'].get('score'),
                    'link': data['job'].get('link'),
                }
                for job_id, data in proposals.items()
            ]
        }
        
        summary_file = self.logs_dir / f"proposals-{datetime.now().strftime('%Y-%m-%d')}.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n✅ Auto-bid complete!")
        print(f"📊 Summary: {summary_file}")
        print(f"📁 Proposals: {self.proposals_dir}/")
        print()
        print("⚠️  NEXT STEP: Review proposals and submit manually")
        print("   (Automatic submission will be added in Phase 3)")


def main():
    """Run bid workflow"""
    
    workflow = BidWorkflow()
    
    # Check command line args
    if len(sys.argv) > 1:
        if sys.argv[1] == '--auto':
            # Auto mode
            max_bids = int(sys.argv[2]) if len(sys.argv) > 2 else 3
            workflow.auto_bid_mode(max_bids=max_bids)
        elif sys.argv[1] == '--help':
            print("Usage:")
            print("  ./bid_workflow.py             # Interactive mode")
            print("  ./bid_workflow.py --auto [N]  # Auto-generate N proposals")
            print("  ./bid_workflow.py --help      # Show this help")
        else:
            print(f"Unknown option: {sys.argv[1]}")
            print("Use --help for usage info")
    else:
        # Interactive mode
        workflow.interactive_bid_mode()


if __name__ == "__main__":
    main()
