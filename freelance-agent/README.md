# Autonomous Freelancer Agent System

**Status**: Phase 1 - Job Discovery MVP (In Progress)  
**Started**: 2026-02-26  
**Goal**: Autonomous agent that finds, bids on, completes, and delivers freelance work

## Current Phase: Job Discovery MVP

**Objective**: Get 5+ quality job leads per day from Upwork and other platforms

### Phase 1 Components
1. ✅ Project structure created
2. ⏳ Upwork API integration
3. ⏳ Browser automation fallback (Freelancer.com, HackerNews)
4. ⏳ Job filtering & scoring system
5. ⏳ Daily briefing to Telegram

## Project Structure

```
freelance-agent/
├── scout/              # Job discovery agent
│   ├── upwork.py      # Upwork API client
│   ├── scraper.py     # Browser-based scraping
│   ├── filters.py     # Job filtering logic
│   └── scorer.py      # Job quality scoring
├── proposals/          # Proposal generation
├── portfolio/          # Past work & capabilities
├── executor/           # Code execution agents
├── qa/                 # Quality assurance
├── orchestrator/       # Strategic decision maker
├── config/             # Configuration files
├── logs/               # Activity logs
└── data/               # Job database, leads
```

## Quick Start

### 1. Setup Upwork API
```bash
# Get Upwork API credentials
# https://www.upwork.com/developer/apps

# Add to environment
export UPWORK_API_KEY="your_key"
export UPWORK_API_SECRET="your_secret"
```

### 2. Run Scout Agent
```bash
python scout/upwork.py --test
```

### 3. Check Daily Leads
```bash
cat logs/leads-$(date +%Y-%m-%d).json | jq
```

## Success Metrics (Phase 1)
- [ ] 5+ quality leads per day
- [ ] 80%+ filter accuracy (no junk jobs)
- [ ] Telegram integration for daily briefings
- [ ] Database of 100+ scraped jobs

## Next: Phase 2 (Proposal Automation)
Once we hit Phase 1 metrics, move to automated proposal writing and bidding.

---
See `../autonomous-freelancer-plan.md` for full roadmap.
