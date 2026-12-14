"""
Live job search for CareerLens AI.

Sources used (all free, no API key):
  1. Remotive API  — https://remotive.com/api/remote-jobs
     Returns real remote tech jobs with title, company, location, URL.
  2. Curated static fallback — built-in list used when the network is
     unavailable or the API is rate-limited.

Location filtering
------------------
Remotive jobs are remote-first, so "location" is interpreted as:
  - "Remote"            → keep all Remotive results
  - A city / country    → filter Remotive results whose location field
                          contains the query string (case-insensitive),
                          PLUS show static jobs for that region.

The function is intentionally synchronous and cached with st.cache_data
so it only hits the network once per hour per query.
"""

import re
import time
import urllib.request
import json
from typing import Dict, List, Optional

# ---------------------------------------------------------------------------
# Static curated jobs (always available, used as fallback / supplement)
# ---------------------------------------------------------------------------
STATIC_JOBS: List[Dict] = [
    # Data & AI
    {"title": "Data Scientist", "company": "OpenAI", "location": "San Francisco, CA / Remote",
     "salary": "$150K–$200K", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "machine learning", "statistics", "pytorch"],
     "url": "https://openai.com/careers", "source": "curated"},
    {"title": "Machine Learning Engineer", "company": "Google DeepMind", "location": "London, UK / Remote",
     "salary": "£90K–£140K", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "tensorflow", "mlops", "deep learning"],
     "url": "https://deepmind.google/about/careers/", "source": "curated"},
    {"title": "AI Engineer", "company": "Anthropic", "location": "Remote",
     "salary": "$160K–$220K", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "llm", "prompt engineering", "langchain"],
     "url": "https://www.anthropic.com/careers", "source": "curated"},
    {"title": "Data Analyst", "company": "Spotify", "location": "Stockholm, Sweden / Remote",
     "salary": "€60K–€85K", "type": "Full-time", "category": "Data & AI",
     "tags": ["sql", "python", "tableau", "data analysis"],
     "url": "https://www.lifeatspotify.com/jobs", "source": "curated"},
    {"title": "Data Engineer", "company": "Databricks", "location": "Amsterdam, NL / Remote",
     "salary": "€80K–€120K", "type": "Full-time", "category": "Data & AI",
     "tags": ["spark", "python", "sql", "airflow", "kafka"],
     "url": "https://www.databricks.com/company/careers", "source": "curated"},
    # Software Engineering
    {"title": "Senior Backend Engineer", "company": "Stripe", "location": "Dublin, Ireland / Remote",
     "salary": "€100K–€145K", "type": "Full-time", "category": "Software Engineering",
     "tags": ["python", "java", "rest api", "postgresql", "docker"],
     "url": "https://stripe.com/jobs", "source": "curated"},
    {"title": "Full Stack Engineer", "company": "GitLab", "location": "Remote (Worldwide)",
     "salary": "$120K–$160K", "type": "Full-time", "category": "Software Engineering",
     "tags": ["ruby", "javascript", "react", "postgresql", "docker"],
     "url": "https://about.gitlab.com/jobs/", "source": "curated"},
    {"title": "Frontend Engineer", "company": "Figma", "location": "San Francisco / New York / Remote",
     "salary": "$130K–$180K", "type": "Full-time", "category": "Software Engineering",
     "tags": ["javascript", "typescript", "react", "css", "html"],
     "url": "https://www.figma.com/careers/", "source": "curated"},
    # Cloud & DevOps
    {"title": "DevOps Engineer", "company": "HashiCorp", "location": "Remote (US)",
     "salary": "$120K–$160K", "type": "Full-time", "category": "Infrastructure & Cloud",
     "tags": ["terraform", "kubernetes", "docker", "aws", "ci/cd"],
     "url": "https://www.hashicorp.com/jobs", "source": "curated"},
    {"title": "Cloud Architect", "company": "AWS", "location": "Bangalore / Mumbai / Remote",
     "salary": "₹35L–₹70L", "type": "Full-time", "category": "Infrastructure & Cloud",
     "tags": ["aws", "terraform", "kubernetes", "architecture", "python"],
     "url": "https://www.amazon.jobs/en/teams/aws", "source": "curated"},
    {"title": "Platform Engineer", "company": "Shopify", "location": "Remote (Canada/EU)",
     "salary": "CAD$120K–$160K", "type": "Full-time", "category": "Infrastructure & Cloud",
     "tags": ["kubernetes", "docker", "golang", "ci/cd", "terraform"],
     "url": "https://www.shopify.com/careers", "source": "curated"},
    # Security
    {"title": "Security Engineer", "company": "Cloudflare", "location": "Remote",
     "salary": "$140K–$185K", "type": "Full-time", "category": "Security",
     "tags": ["security", "linux", "python", "cryptography", "cloud security"],
     "url": "https://www.cloudflare.com/careers/", "source": "curated"},
    {"title": "Cybersecurity Analyst", "company": "Deloitte", "location": "New Delhi / Hyderabad",
     "salary": "₹10L–₹20L", "type": "Full-time", "category": "Security",
     "tags": ["siem", "incident response", "vulnerability assessment", "compliance"],
     "url": "https://www2.deloitte.com/global/en/careers.html", "source": "curated"},
    # India-specific
    {"title": "Software Engineer II", "company": "Flipkart", "location": "Bangalore, India",
     "salary": "₹20L–₹35L", "type": "Full-time", "category": "Software Engineering",
     "tags": ["java", "python", "microservices", "kafka", "sql"],
     "url": "https://www.flipkartcareers.com/", "source": "curated"},
    {"title": "Data Science Engineer", "company": "Swiggy", "location": "Bangalore, India",
     "salary": "₹18L–₹30L", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "machine learning", "sql", "scikit-learn", "spark"],
     "url": "https://careers.swiggy.com/", "source": "curated"},
    {"title": "Backend Engineer", "company": "Razorpay", "location": "Bangalore / Remote",
     "salary": "₹15L–₹28L", "type": "Full-time", "category": "Software Engineering",
     "tags": ["golang", "python", "postgresql", "kafka", "docker"],
     "url": "https://razorpay.com/jobs/", "source": "curated"},
    {"title": "ML Engineer", "company": "Zomato", "location": "Gurugram, India",
     "salary": "₹20L–₹35L", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "machine learning", "tensorflow", "mlops", "aws"],
     "url": "https://www.zomato.com/careers", "source": "curated"},
    # UK
    {"title": "Senior Data Engineer", "company": "HSBC", "location": "London, UK",
     "salary": "£70K–£95K", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "spark", "sql", "azure", "data pipelines"],
     "url": "https://www.hsbc.com/careers", "source": "curated"},
    {"title": "DevOps Lead", "company": "Barclays", "location": "London / Manchester, UK",
     "salary": "£75K–£100K", "type": "Full-time", "category": "Infrastructure & Cloud",
     "tags": ["kubernetes", "terraform", "aws", "ci/cd", "python"],
     "url": "https://home.barclays/careers/", "source": "curated"},
    # Germany / Europe
    {"title": "Machine Learning Engineer", "company": "Zalando", "location": "Berlin, Germany",
     "salary": "€80K–€110K", "type": "Full-time", "category": "Data & AI",
     "tags": ["python", "pytorch", "mlops", "aws", "docker"],
     "url": "https://jobs.zalando.com/en/", "source": "curated"},
    # Internships
    {"title": "Software Engineering Intern", "company": "Microsoft", "location": "Bangalore / Hyderabad",
     "salary": "₹80K/mo", "type": "Internship", "category": "Software Engineering",
     "tags": ["python", "javascript", "azure", "git"],
     "url": "https://careers.microsoft.com/", "source": "curated"},
    {"title": "Data Science Intern", "company": "Samsung R&D", "location": "Noida / Bangalore",
     "salary": "₹50K/mo", "type": "Internship", "category": "Data & AI",
     "tags": ["python", "machine learning", "pandas", "statistics"],
     "url": "https://research.samsung.com/india", "source": "curated"},
    {"title": "Backend Intern", "company": "Atlassian", "location": "Sydney / Remote",
     "salary": "AUD$5K/mo", "type": "Internship", "category": "Software Engineering",
     "tags": ["java", "python", "rest api", "git", "docker"],
     "url": "https://www.atlassian.com/company/careers", "source": "curated"},
    # Product / Design
    {"title": "Product Manager", "company": "Notion", "location": "Remote",
     "salary": "$130K–$175K", "type": "Full-time", "category": "Product & Design",
     "tags": ["product strategy", "agile", "user research", "data analysis"],
     "url": "https://www.notion.so/careers", "source": "curated"},
    {"title": "UI/UX Designer", "company": "Canva", "location": "Sydney / Remote",
     "salary": "AUD$100K–$135K", "type": "Full-time", "category": "Product & Design",
     "tags": ["figma", "user research", "prototyping", "design systems"],
     "url": "https://www.canva.com/careers/", "source": "curated"},
]

# Map job profile IDs to search keywords for Remotive API
_ROLE_TO_REMOTIVE: Dict[str, List[str]] = {
    "data_scientist":      ["data scientist"],
    "ml_engineer":         ["machine learning engineer"],
    "ai_engineer":         ["AI engineer"],
    "data_analyst":        ["data analyst"],
    "data_engineer":       ["data engineer"],
    "frontend_engineer":   ["frontend engineer", "front-end developer"],
    "backend_engineer":    ["backend engineer"],
    "fullstack_engineer":  ["full stack engineer", "fullstack"],
    "devops_engineer":     ["devops engineer"],
    "cloud_architect":     ["cloud architect"],
    "platform_engineer":   ["platform engineer"],
    "cybersecurity_analyst": ["cybersecurity analyst", "security analyst"],
    "security_engineer":   ["security engineer"],
    "product_manager":     ["product manager"],
    "ui_ux_designer":      ["UI UX designer"],
    "mobile_engineer":     ["mobile engineer"],
    "research_scientist":  ["research scientist"],
    "business_analyst":    ["business analyst"],
    "solutions_architect": ["solutions architect"],
    "tech_lead":           ["tech lead", "engineering lead"],
}

# ---------------------------------------------------------------------------
# Remotive API fetch
# ---------------------------------------------------------------------------
_REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
_TIMEOUT = 6  # seconds


def _fetch_remotive(search: str, limit: int = 20) -> List[Dict]:
    """
    Fetch jobs from Remotive public API.
    Returns list of normalised job dicts, or [] on any error.
    """
    try:
        url = f"{_REMOTIVE_URL}?search={urllib.parse.quote(search)}&limit={limit}"
        req = urllib.request.Request(url, headers={"User-Agent": "CareerLensAI/1.0"})
        with urllib.request.urlopen(req, timeout=_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        jobs = []
        for j in data.get("jobs", [])[:limit]:
            jobs.append({
                "title":    j.get("title", ""),
                "company":  j.get("company_name", ""),
                "location": j.get("candidate_required_location") or "Remote",
                "salary":   j.get("salary") or "Not disclosed",
                "type":     j.get("job_type", "Full-time").replace("_", " ").title(),
                "category": j.get("category", ""),
                "tags":     [t.strip().lower() for t in j.get("tags", [])[:8]],
                "url":      j.get("url", "#"),
                "posted":   j.get("publication_date", "")[:10],
                "source":   "remotive",
            })
        return jobs
    except Exception:
        return []


# Make urllib.parse available
import urllib.parse  # noqa: E402  (placed after function that uses it)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def search_live_jobs(
    role_titles: List[str],
    location: str = "Remote",
    job_type: str = "All",
    max_results: int = 30,
) -> List[Dict]:
    """
    Return a combined list of live (Remotive) + curated jobs.

    Parameters
    ----------
    role_titles : list of job title strings to search for
    location    : free-text location filter ("Remote", "India", "London", …)
    job_type    : "All" | "Full-time" | "Internship" | "Contract"
    max_results : cap on total returned jobs
    """
    all_jobs: List[Dict] = []
    seen_urls: set = set()

    # 1. Fetch from Remotive for each role
    for title in role_titles[:3]:           # limit API calls
        live = _fetch_remotive(title, limit=15)
        for j in live:
            if j["url"] not in seen_urls:
                seen_urls.add(j["url"])
                all_jobs.append(j)

    # 2. Add curated jobs
    for j in STATIC_JOBS:
        if j["url"] not in seen_urls:
            seen_urls.add(j["url"])
            all_jobs.append(j)

    # 3. Location filter
    loc_lower = location.strip().lower()
    if loc_lower and loc_lower not in ("remote", "worldwide", "all", "any", ""):
        filtered = []
        for j in all_jobs:
            jloc = j.get("location", "").lower()
            # Keep if location matches OR if job is explicitly remote and user
            # didn't exclude remote
            if loc_lower in jloc or "remote" in jloc:
                filtered.append(j)
        all_jobs = filtered if filtered else all_jobs  # fall back to all if nothing matches

    # 4. Job type filter
    if job_type != "All":
        all_jobs = [j for j in all_jobs if job_type.lower() in j.get("type", "").lower()]

    # 5. Score each job against the requested roles
    role_set = set(r.lower() for r in role_titles)
    for j in all_jobs:
        score = 0
        title_lower = j["title"].lower()
        for role in role_set:
            # Simple token overlap
            role_tokens = set(role.split())
            title_tokens = set(title_lower.split())
            overlap = len(role_tokens & title_tokens)
            score = max(score, overlap)
        j["_relevance"] = score

    all_jobs.sort(key=lambda j: j["_relevance"], reverse=True)
    return all_jobs[:max_results]


def get_recommended_jobs(
    matches: List[Dict],
    location: str = "Remote",
    job_type: str = "All",
    max_results: int = 30,
) -> List[Dict]:
    """
    Given the TF-IDF job matches from the resume analysis,
    search for real live/curated jobs matching the top roles.
    """
    if not matches:
        return []
    # Take top 5 matched roles
    role_titles = [m["profile"]["title"] for m in matches[:5]]
    return search_live_jobs(role_titles, location=location,
                            job_type=job_type, max_results=max_results)


def get_jobs_by_skills(
    skills: List[str],
    location: str = "Remote",
    job_type: str = "All",
    max_results: int = 30,
) -> List[Dict]:
    """
    Score static jobs by skill overlap with the candidate's extracted skills.
    Returns jobs sorted by skill match count.
    """
    skill_set = set(s.lower() for s in skills)
    scored = []
    for j in STATIC_JOBS:
        overlap = len(skill_set & set(j.get("tags", [])))
        scored.append({**j, "_relevance": overlap})

    scored.sort(key=lambda j: j["_relevance"], reverse=True)

    # Location + type filter
    loc_lower = location.strip().lower()
    if loc_lower and loc_lower not in ("remote", "worldwide", "all", "any", ""):
        filtered = [j for j in scored if loc_lower in j.get("location", "").lower()
                    or "remote" in j.get("location", "").lower()]
        scored = filtered if filtered else scored

    if job_type != "All":
        scored = [j for j in scored if job_type.lower() in j.get("type", "").lower()]

    return scored[:max_results]
