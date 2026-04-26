# Job Search Multi-Agent Crew

A **CrewAI** multi-agent system that uses **Serper** to search the internet for job postings related to a given topic and produces a comprehensive skills & learning roadmap.

## Agents

| Agent | Role |
|---|---|
| **Job Market Researcher** | Searches the web for relevant job postings, captures titles, companies, locations, and requirements. |
| **Skills & Learning Path Analyst** | Analyses the postings, extracts and ranks skills, and builds a prioritised learning roadmap with resources. |

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env` and add:

- **OPENAI_API_KEY** – Your OpenAI API key ([platform.openai.com](https://platform.openai.com))
- **SERPER_API_KEY** – Your Serper API key ([serper.dev](https://serper.dev))

### 3. Run

```bash
python main.py
```

You will be prompted to enter a topic (e.g. `Machine Learning Engineer`, `DevOps`, `React Frontend Developer`). The crew will then:

1. Search the internet for recent job postings matching that topic.
2. Extract and rank all required skills, tools, and certifications.
3. Output a final report with a learning roadmap and recommended resources.
