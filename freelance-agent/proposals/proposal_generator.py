#!/usr/bin/env python3
"""
Proposal Generator
Creates personalized proposals based on job requirements and portfolio
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import re


class ProposalGenerator:
    """Generate personalized freelance proposals"""
    
    def __init__(self, portfolio_path="portfolio/portfolio.json"):
        self.project_root = Path(__file__).parent.parent
        self.portfolio_path = self.project_root / portfolio_path
        self.templates_dir = Path(__file__).parent
        
        # Load portfolio
        self.portfolio = self.load_portfolio()
    
    def load_portfolio(self) -> Dict:
        """Load portfolio data"""
        
        if not self.portfolio_path.exists():
            print(f"⚠️  Portfolio not found: {self.portfolio_path}")
            return {}
        
        with open(self.portfolio_path, 'r') as f:
            return json.load(f)
    
    def match_relevant_projects(self, job: Dict, max_projects: int = 2) -> List[Dict]:
        """Find most relevant portfolio projects for this job"""
        
        job_text = f"{job.get('title', '')} {job.get('description', '')}".lower()
        projects = self.portfolio.get('projects', [])
        
        # Score projects by keyword overlap
        scored_projects = []
        
        for project in projects:
            score = 0
            
            # Check tech stack overlap
            for tech in project.get('tech_stack', []):
                if tech.lower() in job_text:
                    score += 2
            
            # Check tags overlap
            for tag in project.get('tags', []):
                if tag.lower() in job_text:
                    score += 1
            
            scored_projects.append((score, project))
        
        # Sort by score and return top N
        scored_projects.sort(reverse=True, key=lambda x: x[0])
        return [p for _, p in scored_projects[:max_projects]]
    
    def extract_key_requirements(self, job: Dict) -> List[str]:
        """Extract key requirements from job description"""
        
        description = job.get('description', '').lower()
        requirements = []
        
        # Common requirement patterns
        patterns = [
            r'(?:must|should|need|require|looking for).*?(?:experience|knowledge|skills?).*?(?:in|with|using)\s+([^.,\n]+)',
            r'(?:proficient|expert|skilled)\s+(?:in|with)\s+([^.,\n]+)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            requirements.extend([m.strip() for m in matches if len(m.strip()) > 3])
        
        return requirements[:5]  # Top 5
    
    def calculate_budget_estimate(self, job: Dict) -> str:
        """Calculate competitive budget estimate"""
        
        budget_str = job.get('budget', 'Not specified')
        
        # If budget is specified, undercut slightly
        numbers = re.findall(r'\$?([\d,]+)', budget_str)
        
        if numbers and len(numbers) >= 2:
            # Range given
            low = int(numbers[0].replace(',', ''))
            high = int(numbers[1].replace(',', ''))
            
            # Bid at lower-mid range for competitiveness
            bid = int((low + high * 0.7) / 1.7)
            return f"${bid:,}"
        
        elif numbers:
            # Single number
            amount = int(numbers[0].replace(',', ''))
            
            # Match or slightly undercut
            bid = int(amount * 0.95)
            return f"${bid:,}"
        
        # No budget info - estimate based on description length/complexity
        desc_length = len(job.get('description', ''))
        
        if desc_length < 200:
            return "$200-500 (Quick task)"
        elif desc_length < 500:
            return "$500-1000 (Standard project)"
        else:
            return "$1000-2000 (Complex project)"
    
    def generate_proposal(self, job: Dict, tone: str = "professional") -> str:
        """Generate complete proposal for a job"""
        
        # Extract job details
        title = job.get('title', 'this project')
        description = job.get('description', '')[:300]  # First 300 chars
        
        # Match relevant portfolio projects
        relevant_projects = self.match_relevant_projects(job)
        
        # Extract requirements
        requirements = self.extract_key_requirements(job)
        
        # Calculate budget
        budget_estimate = self.calculate_budget_estimate(job)
        
        # Get freelancer info
        freelancer = self.portfolio.get('freelancer', {})
        name = freelancer.get('name', 'I')
        bio_short = freelancer.get('bio', '')[:150]
        
        # Build proposal
        proposal = []
        
        # Opening (personalized)
        proposal.append(f"Hi there! 👋\n")
        proposal.append(f"I'm interested in your project: **{title}**\n")
        
        # Quick intro
        proposal.append(f"{bio_short}\n")
        
        # Address requirements
        if requirements:
            proposal.append(f"**Why I'm a great fit:**")
            for req in requirements[:3]:
                proposal.append(f"✓ {req}")
            proposal.append("")
        
        # Relevant experience
        if relevant_projects:
            proposal.append(f"**Relevant Experience:**")
            for project in relevant_projects:
                proposal.append(f"• **{project['title']}** - {project['description'][:100]}")
                proposal.append(f"  Tech: {', '.join(project['tech_stack'][:4])}")
            proposal.append("")
        
        # Approach/Value proposition
        proposal.append(f"**My Approach:**")
        proposal.append("1. Quick start - I'll dive into requirements immediately")
        proposal.append("2. Clear communication - Daily updates on progress")
        proposal.append("3. Quality delivery - Tested, documented, production-ready")
        proposal.append("")
        
        # Budget
        proposal.append(f"**Estimated Budget:** {budget_estimate}")
        proposal.append(f"**Timeline:** Quick turnaround (details after requirement review)")
        proposal.append("")
        
        # Call to action
        proposal.append("I'm available to start immediately. Let's discuss your requirements in detail!")
        proposal.append("")
        proposal.append(f"Best regards,")
        proposal.append(f"{name}")
        
        # Stats footer
        stats = self.portfolio.get('stats', {})
        if stats:
            proposal.append(f"\n---")
            proposal.append(f"⭐ {stats.get('avg_rating', 5.0)}/5.0 rating | {stats.get('completion_rate', '100%')} completion | <{stats.get('response_time', '2h')} response")
        
        return "\n".join(proposal)
    
    def generate_batch(self, jobs: List[Dict], max_proposals: int = 5) -> Dict[str, str]:
        """Generate proposals for multiple jobs"""
        
        proposals = {}
        
        for job in jobs[:max_proposals]:
            job_id = job.get('id', '')
            if job_id:
                proposals[job_id] = self.generate_proposal(job)
        
        return proposals
    
    def save_proposal(self, job_id: str, proposal: str, output_dir: str = "proposals"):
        """Save proposal to file"""
        
        output_path = self.project_root / output_dir / f"proposal-{job_id}.md"
        
        with open(output_path, 'w') as f:
            f.write(proposal)
        
        print(f"💾 Saved proposal: {output_path}")
        return output_path


def main():
    """Test proposal generator"""
    
    print("📝 Proposal Generator - Test")
    print("=" * 70)
    
    generator = ProposalGenerator()
    
    # Load a sample job
    sample_job = {
        "id": "test-001",
        "title": "Python Web Scraping Task",
        "description": "Need someone to scrape data from a website and export to CSV. Must have Python experience and knowledge of BeautifulSoup or Scrapy. Quick 2-day project.",
        "budget": "$300-500",
    }
    
    print(f"\n📋 Sample Job: {sample_job['title']}")
    print(f"💰 Budget: {sample_job['budget']}\n")
    
    # Generate proposal
    proposal = generator.generate_proposal(sample_job)
    
    print("=" * 70)
    print("📄 GENERATED PROPOSAL:")
    print("=" * 70)
    print(proposal)
    print("=" * 70)
    
    # Save to file
    generator.save_proposal(sample_job['id'], proposal)
    
    print("\n✅ Proposal generation test complete!")


if __name__ == "__main__":
    main()
