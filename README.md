# AutoGig - Autonomous Freelance Agent

🤖 **Autonomous AI agent that discovers freelance gigs, writes proposals, and automates bidding.**

[![Phase 1](https://img.shields.io/badge/Phase%201-Complete-success)](freelance-agent/)
[![Phase 2](https://img.shields.io/badge/Phase%202-In%20Progress-yellow)](freelance-agent/)
[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://python.org)

---

## 🚀 What It Does

AutoGig is a multi-agent system that handles your freelance hustle end-to-end:

- **🔍 Discovers** 400+ quality gigs daily from HackerNews, Upwork, and more
- **📝 Generates** personalized AI-powered proposals
- **💰 Filters** for profitable small tasks ($100-$2000)
- **⚡ Automates** the entire bidding workflow
- **📊 Tracks** metrics and optimizes strategy

**Goal:** Fully autonomous freelancer that earns while you sleep.

---

## 📊 Current Status

| Component | Status | Progress |
|-----------|--------|----------|
| Job Discovery | ✅ Live | 100% |
| Proposal Generation | 🔄 Testing | 40% |
| Work Execution | ⏳ Planned | 0% |
| **Overall** | **🔄** | **30%** |

**Latest Results:**
- 881 jobs scraped/day
- 415 quality matches
- Daily automation active

---

## 📁 Project Structure

```
autogig/
├── freelance-agent/          # Main AutoGig system
│   ├── scout/                # Job discovery scrapers
│   ├── proposals/            # AI proposal generator
│   ├── portfolio/            # Credentials & projects
│   ├── run_scout.py          # Main pipeline
│   └── bid_workflow.py       # Bidding automation
├── autonomous-freelancer-plan.md  # Full roadmap
└── memory/                   # Development logs
```

---

## 🎯 Quick Start

See **[freelance-agent/QUICKSTART.md](freelance-agent/QUICKSTART.md)** for complete setup and usage.

```bash
# Clone the repo
git clone https://github.com/niket-sharma/autogig.git
cd autogig/freelance-agent

# Setup
./setup.sh

# Run job discovery
./run_scout.py

# Generate proposals
./bid_workflow.py --auto 3
```

---

## 📖 Documentation

- **[QUICKSTART.md](freelance-agent/QUICKSTART.md)** - Setup & daily workflow
- **[BUILD_SUMMARY.md](freelance-agent/BUILD_SUMMARY.md)** - Architecture & results
- **[STATUS.md](freelance-agent/STATUS.md)** - Current progress
- **[autonomous-freelancer-plan.md](autonomous-freelancer-plan.md)** - Full 12-week roadmap

---

## 🛠️ Tech Stack

- **Python 3.12** - Core language
- **OpenClaw** - Agent orchestration
- **Claude (Anthropic)** - AI proposal generation
- **HackerNews API** - Job discovery
- **BeautifulSoup** - Web scraping

---

## 🎯 Roadmap

### ✅ Phase 1: Job Discovery (Complete)
- HackerNews scraper
- Multi-platform aggregation
- Quality filtering
- Daily automation

### 🔄 Phase 2: Proposals (In Progress)
- AI proposal generator
- Portfolio system
- Bid workflow
- Manual testing validation

### ⏳ Phase 3: Execution (Planned)
- Codex executor for work delivery
- QA automation
- Client communication
- End-to-end autonomy

---

## 📈 Results

**From latest run (2026-02-28):**
```
Jobs discovered:    881
Quality matches:    415
Pass rate:          47%
Time to run:        ~30 seconds
Automation:         ✅ Daily (9 AM EST)
```

**Sample opportunities found:**
- Convoy (Seattle) - JavaScript/React - $749
- Interview Schedule (Remote) - Full-stack - $200
- Hatch (SF) - Financial products - $200-$5,000
- Thumbtack - Marketplace - $700
- ...and 411 more

---

## 🤝 Contributing

This is a personal project demonstrating autonomous AI agents. Feel free to:
- Fork and adapt for your own use
- Report issues or suggestions
- Share your results

---

## 📄 License

MIT License - See [LICENSE](LICENSE) for details

---

## 🙏 Acknowledgments

Built with:
- [OpenClaw](https://openclaw.ai) - Agent framework
- [Anthropic Claude](https://anthropic.com) - AI capabilities
- HackerNews Algolia API - Job data

---

**Current Status:** Phase 1 complete, Phase 2 in testing. First contract validation pending.

**Next Milestone:** Win first freelance contract within 2 weeks.

**Start exploring:** [freelance-agent/](freelance-agent/)
