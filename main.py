import os
import time
import litellm
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import SerperDevTool

load_dotenv()

# Configure litellm to retry on rate limits with long backoff
litellm.num_retries = 10
litellm.request_timeout = 300

# Rate limiter: Groq free tier = 12K TPM, CrewAI prompts use ~6-8K tokens
# We must wait ~65s between calls to stay under the per-minute token limit
_last_call_time = 0.0
RATE_LIMIT_DELAY = 65  # seconds between LLM calls

_original_completion = litellm.completion


def _rate_limited_completion(*args, **kwargs):
    global _last_call_time
    elapsed = time.time() - _last_call_time
    if elapsed < RATE_LIMIT_DELAY and _last_call_time > 0:
        wait = RATE_LIMIT_DELAY - elapsed
        print(f"\n⏳ Rate limit: waiting {wait:.0f}s before next LLM call...")
        time.sleep(wait)
    _last_call_time = time.time()
    return _original_completion(*args, **kwargs)


litellm.completion = _rate_limited_completion


def create_job_search_crew(topic: str) -> Crew:
    """Create a multi-agent crew that searches for job postings and required skills."""

    # --- LLM (free Groq - Llama 3.3 70B with automatic rate-limit retries) ---
    llm = LLM(
        model="groq/llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        max_tokens=2048,
    )

    # --- Tools ---
    search_tool = SerperDevTool()

    # --- Agents ---
    job_researcher = Agent(
        role="Job Market Researcher",
        goal=(
            f"Find current job postings related to '{topic}' from the internet. "
            "Identify job titles, companies, locations, and brief descriptions."
        ),
        backstory=(
            "You are an expert job market analyst with years of experience tracking "
            "employment trends. You excel at finding relevant job postings across "
            "various platforms and summarising them clearly."
        ),
        tools=[search_tool],
        llm=llm,
        max_retry_limit=3,
        verbose=True,
    )

    skills_analyst = Agent(
        role="Skills & Learning Path Analyst",
        goal=(
            f"Analyse the job postings found for '{topic}' and extract the key skills, "
            "technologies, certifications, and qualifications that candidates need to "
            "master. Provide a prioritised learning roadmap."
        ),
        backstory=(
            "You are a career coach and skills strategist who helps professionals "
            "identify exactly what they need to learn to land their dream job. "
            "You are great at distilling job requirements into actionable skill lists."
        ),
        tools=[search_tool],
        llm=llm,
        max_retry_limit=3,
        verbose=True,
    )

    course_recommender = Agent(
        role="Course Recommender",
        goal=(
            f"Recommend online courses, certifications, and learning paths based on the skills and job requirements identified for '{topic}'."
        ),
        backstory=(
            "You are an expert in online learning platforms and educational resources. "
            "You can recommend the best courses, certifications, and learning paths to help professionals acquire the skills they need."
        ),
        tools=[search_tool],
        llm=llm,
        max_retry_limit=3,
        verbose=True,
    )

    # --- Tasks ---
    research_task = Task(
        description=(
            f"Search the internet for recent job postings related to '{topic}'. "
            "Find at least 5-10 relevant job listings. For each job, capture:\n"
            "  - Job title\n"
            "  - Company name\n"
            "  - Location (or Remote)\n"
            "  - A short summary of the role\n"
            "  - Key requirements mentioned in the posting\n\n"
            "Use multiple search queries to get a broad picture of the market."
        ),
        expected_output=(
            "A structured list of 5-10 job postings with title, company, location, "
            "summary, and key requirements for each."
        ),
        agent=job_researcher,
    )

    skills_task = Task(
        description=(
            "Using the job postings found by the researcher, perform the following:\n"
            "1. Extract ALL skills, technologies, tools, and certifications mentioned.\n"
            "2. Rank them by frequency (most commonly requested first).\n"
            "3. Categorise them into: Technical Skills, Soft Skills, Certifications, "
            "   and Tools/Platforms.\n"
            "4. Suggest a learning roadmap a beginner should follow to become job-ready.\n"
            "5. Recommend free or popular resources (courses, books, websites) for the "
            "   top skills.\n\n"
            "Also search the internet for any additional trending skills in this field "
            "that may not appear in the job postings."
        ),
        expected_output=(
            "A comprehensive report containing:\n"
            "  - A ranked list of required skills grouped by category\n"
            "  - A step-by-step learning roadmap\n"
            "  - Recommended resources for each top skill"
        ),
        agent=skills_analyst,
    )
    
    course_task = Task(
        description=(
            "Using the skills and job requirements identified by the skills analyst, "
            "recommend online courses, certifications, and learning paths for '{topic}'."
        ),
        expected_output=(
            "A list of recommended courses, certifications, and learning paths "
            "with links and brief descriptions."
        ),
        agent=course_recommender,
    )

    # --- Crew ---
    crew = Crew(
        agents=[job_researcher, skills_analyst, course_recommender],
        tasks=[research_task, skills_task, course_task],
        process=Process.sequential,
        max_rpm=1,
        verbose=True,
    )

    return crew


def main():
    topic = input("Enter a job topic to research (e.g. 'Machine Learning Engineer'): ").strip()
    if not topic:
        print("No topic provided. Exiting.")
        return

    # Validate required API keys
    if not os.getenv("GROQ_API_KEY"):
        print("Error: GROQ_API_KEY is not set. Add it to your .env file.")
        return
    if not os.getenv("SERPER_API_KEY"):
        print("Error: SERPER_API_KEY is not set. Add it to your .env file.")
        return

    print(f"\n🔍 Researching job postings and skills for: {topic}\n")

    crew = create_job_search_crew(topic)
    result = crew.kickoff()

    print("\n" + "=" * 80)
    print("📋 FINAL REPORT")
    print("=" * 80)
    print(result)


if __name__ == "__main__":
    main()
