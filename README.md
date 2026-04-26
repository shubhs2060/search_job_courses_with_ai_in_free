# Job Search Multi-Agent Crew

A **completely free** multi-agent system built with **CrewAI** that uses **Groq** (free LLM) and **Serper** (free search API) to find job postings for any topic and generate a skills roadmap with course recommendations.

**No paid APIs required** — everything runs on free tiers. Anyone can use it.

## Agents

| Agent | Role |
|---|---|
| **Job Market Researcher** | Searches the web for relevant job postings, captures titles, companies, locations, and requirements. |
| **Skills & Learning Path Analyst** | Analyses the postings, extracts and ranks skills, and builds a prioritised learning roadmap. |
| **Course Recommender** | Recommends online courses, certifications, and learning paths based on the identified skills. |

## Tech Stack

- **LLM**: [Groq](https://groq.com) — free tier, running Llama 3.3 70B (no credit card needed)
- **Search**: [Serper](https://serper.dev) — free tier, 2,500 searches included
- **Framework**: [CrewAI](https://crewai.com) — open-source multi-agent orchestration

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get your free API keys

Both keys are **completely free** — no credit card required.

| Key | Where to get it | Free tier |
|---|---|---|
| **GROQ_API_KEY** | [console.groq.com/keys](https://console.groq.com/keys) | 12K tokens/min, unlimited |
| **SERPER_API_KEY** | [serper.dev](https://serper.dev) | 2,500 free searches |

### 3. Configure API keys

```bash
cp .env.example .env
```

Edit `.env` and paste your keys:

```
GROQ_API_KEY=gsk_your_key_here
SERPER_API_KEY=your_key_here
```

### 4. Run

```bash
python main.py
```

You will be prompted to enter a topic (e.g. `Machine Learning Engineer`, `DevOps`, `React Frontend Developer`). The crew will then:

1. Search the internet for recent job postings matching that topic.
2. Extract and rank all required skills, tools, and certifications.
3. Recommend courses, certifications, and learning paths for the top skills.
4. Output a final comprehensive report.

> **Note**: The app takes ~10 minutes per run due to Groq free-tier rate limits (12K tokens/min). A built-in rate limiter automatically paces requests so it completes without errors.
