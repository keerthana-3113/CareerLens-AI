"""
Career path recommender and skill gap analyzer.
"""

from typing import Dict, List, Optional


# Skill learning resources: skill -> (resource_name, url_or_note)
LEARNING_RESOURCES: Dict[str, List[str]] = {
    "python": ["Python.org official tutorial", "Automate the Boring Stuff (free online)"],
    "machine learning": ["Coursera ML Specialization (Andrew Ng)", "fast.ai (free)"],
    "deep learning": ["fast.ai Deep Learning (free)", "Deep Learning Specialization (Coursera)"],
    "tensorflow": ["TensorFlow official tutorials (tensorflow.org)", "TF Developer Certificate"],
    "pytorch": ["PyTorch tutorials (pytorch.org)", "fast.ai"],
    "sql": ["Mode SQL Tutorial (free)", "SQLZoo (free)", "W3Schools SQL"],
    "docker": ["Docker official docs", "Play with Docker (free)"],
    "kubernetes": ["Kubernetes.io interactive tutorial", "KodeKloud (free tier)"],
    "aws": ["AWS Skill Builder (free tier)", "AWS Cloud Practitioner (free labs)"],
    "azure": ["Microsoft Learn (free)", "Azure Fundamentals"],
    "gcp": ["Google Cloud Skills Boost (free tier)", "Qwiklabs"],
    "react": ["React official docs", "Scrimba React Course (free)"],
    "typescript": ["TypeScript handbook (typescriptlang.org)", "Total TypeScript (free)"],
    "git": ["Pro Git book (free online)", "Learn Git Branching (free interactive)"],
    "linux": ["Linux Journey (free)", "OverTheWire: Bandit (free)"],
    "data analysis": ["Kaggle Learn (free)", "Pandas documentation"],
    "data visualization": ["Matplotlib tutorials", "Plotly Express docs"],
    "statistics": ["Khan Academy Statistics (free)", "StatQuest YouTube channel"],
    "scikit-learn": ["scikit-learn documentation", "Kaggle competitions"],
    "nlp": ["Hugging Face NLP Course (free)", "Stanford CS224n (free lectures)"],
    "computer vision": ["fast.ai vision (free)", "OpenCV tutorials"],
    "llm": ["Hugging Face LLM Course (free)", "LangChain docs"],
    "langchain": ["LangChain documentation", "LangChain tutorials on YouTube"],
    "terraform": ["HashiCorp Learn (free)", "Terraform official docs"],
    "ci/cd": ["GitHub Actions docs", "GitLab CI docs"],
    "spark": ["Databricks Community Edition (free)", "Spark by Examples"],
    "airflow": ["Apache Airflow docs", "Astronomer Academy (free tier)"],
    "tableau": ["Tableau Public (free)", "Tableau e-Learning (free)"],
    "power bi": ["Microsoft Learn Power BI (free)", "SQLBI (free articles)"],
    "figma": ["Figma Academy (free)", "Figma YouTube channel"],
    "agile": ["Scrum Guide (free PDF)", "Atlassian Agile Coach (free)"],
    "security": ["TryHackMe (free tier)", "OWASP Top 10 (free)"],
    "penetration testing": ["TryHackMe (free tier)", "HackTheBox (free tier)"],
    "cloud services": ["AWS/Azure/GCP free tiers", "A Cloud Guru (free tier)"],
    "fastapi": ["FastAPI official documentation", "TestDriven.io FastAPI tutorials"],
    "flask": ["Flask Mega Tutorial (free)", "Flask official docs"],
    "django": ["Django official tutorial", "Django Girls Tutorial (free)"],
    "nodejs": ["Node.js official docs", "The Odin Project (free)"],
    "rust": ["The Rust Book (free online)", "Rustlings (free exercises)"],
    "golang": ["Tour of Go (free)", "Go by Example (free)"],
    "mlops": ["Full Stack Deep Learning (free)", "Made With ML (free)"],
    "prompt engineering": ["Learn Prompting (free)", "OpenAI Prompt Engineering Guide (free)"],
    "hugging face": ["Hugging Face Course (free)", "Transformers docs"],
    "vector databases": ["Pinecone Learning Center (free)", "Weaviate docs"],
    "rag": ["LangChain RAG tutorial (free)", "Llama Index docs"],
    "flutter": ["Flutter official docs", "Flutter YouTube channel"],
    "react native": ["React Native official docs", "Expo docs"],
    "kubernetes": ["Kubernetes.io tutorials", "KodeKloud free labs"],
    "data warehousing": ["Kimball Group resources", "Snowflake University (free)"],
    "dbt": ["dbt docs", "dbt Learn (free)"],
    "kafka": ["Confluent Kafka tutorials (free)", "Apache Kafka docs"],
    "default": ["Coursera (free audit)", "edX (free audit)", "YouTube tutorials", "Official documentation"],
}


def get_learning_resource(skill: str) -> List[str]:
    """Return learning resources for a given skill."""
    return LEARNING_RESOURCES.get(skill.lower(), LEARNING_RESOURCES["default"])


def analyze_skill_gap(
    resume_skills: List[str],
    target_job: Dict,
) -> Dict:
    """
    Compute skill gap between resume and a target job profile.
    Returns detailed gap analysis with priorities.
    """
    resume_set = set(s.lower() for s in resume_skills)
    required = target_job.get("required_skills", [])
    preferred = target_job.get("preferred_skills", [])

    missing_required = [s for s in required if s.lower() not in resume_set]
    missing_preferred = [s for s in preferred if s.lower() not in resume_set]
    matched_required = [s for s in required if s.lower() in resume_set]
    matched_preferred = [s for s in preferred if s.lower() in resume_set]

    total_skills = len(required) + len(preferred)
    matched_total = len(matched_required) + len(matched_preferred)

    readiness_pct = round((matched_total / total_skills * 100) if total_skills > 0 else 0, 1)

    # Prioritize missing skills: required first, then preferred
    gap_items = []
    for skill in missing_required:
        gap_items.append({
            "skill": skill,
            "priority": "High",
            "reason": "Required skill",
            "resources": get_learning_resource(skill),
        })
    for skill in missing_preferred:
        gap_items.append({
            "skill": skill,
            "priority": "Medium",
            "reason": "Preferred skill",
            "resources": get_learning_resource(skill),
        })

    return {
        "job_title": target_job["title"],
        "readiness_pct": readiness_pct,
        "matched_required": matched_required,
        "matched_preferred": matched_preferred,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
        "gap_items": gap_items,
        "total_gap": len(missing_required) + len(missing_preferred),
    }


def recommend_career_paths(
    top_matches: List[Dict],
    all_profiles: List[Dict],
    max_paths: int = 3,
) -> List[Dict]:
    """
    Based on top job matches, recommend career progression paths.
    Returns a list of career path recommendations with steps.
    """
    if not top_matches:
        return []

    profile_map = {p["id"]: p for p in all_profiles}
    recommendations = []
    seen_starts = set()

    for match in top_matches[:3]:
        profile = match["profile"]
        start_id = profile["id"]

        if start_id in seen_starts:
            continue
        seen_starts.add(start_id)

        # Build a 3-step path
        path_steps = [profile]
        next_ids = profile.get("career_paths", [])

        for next_id in next_ids[:2]:
            next_profile = profile_map.get(next_id)
            if next_profile and next_profile not in path_steps:
                path_steps.append(next_profile)

        recommendations.append({
            "starting_role": profile["title"],
            "match_score": match["score"],
            "path": path_steps,
            "rationale": _build_rationale(match),
        })

        if len(recommendations) >= max_paths:
            break

    return recommendations


def _build_rationale(match: Dict) -> str:
    """Generate a brief text rationale for the career recommendation."""
    profile = match["profile"]
    matched = match["matched_required"]
    n_match = len(matched)
    total = match["total_required"]
    pct = match["skill_match_pct"]

    if pct >= 70:
        strength = "strong"
    elif pct >= 40:
        strength = "solid"
    else:
        strength = "partial"

    top_skills = ", ".join(matched[:3]) if matched else "general skills"
    return (
        f"You have a {strength} skill match ({n_match}/{total} required skills). "
        f"Your strongest matching skills include {top_skills}. "
        f"This role is in the {profile['category']} domain with {profile['growth']} growth."
    )


def compute_resume_score(analysis: Dict, top_match: Optional[Dict] = None) -> Dict:
    """
    Compute two distinct scores and an overall composite (0–100).

    Resume Quality Score (60 pts total)
    ------------------------------------
    Measures how well-constructed the resume itself is, independent of any
    specific job.  A student with a great resume can still score well here.

    • Skill breadth      (0–25) : number of distinct skills listed
    • Skill diversity    (0–15) : how many skill categories are represented
    • Resume completeness(0–10) : standard sections present
    • Experience density (0–10) : internships + projects count even for students

    Job Compatibility Score (40 pts total)
    ----------------------------------------
    Measures fit against the best-matching job profile.  Explicitly tied to
    the matched role so users can see which number changes when they target a
    different role.

    • Required skill match  (0–25) : fraction of required skills present
    • Preferred skill match (0–10) : fraction of preferred skills present
    • Experience level fit  (0–5)  : years vs. role's expected level

    The two sub-totals are reported separately so a student resume is not
    penalised on "Resume Quality" just because they have 0 professional years.
    """
    scores: Dict = {}

    # ── Resume Quality (max 60) ───────────────────────────────────────────
    # Skill breadth (0–25): 25 pts for 25+ skills
    skill_count = analysis.get("skill_count", 0)
    scores["skill_breadth"] = round(min(skill_count / 25 * 25, 25), 1)

    # Skill diversity (0–15): 15 pts for 5+ categories
    n_categories = len(analysis.get("skill_categories", {}))
    scores["skill_diversity"] = round(min(n_categories / 5 * 15, 15), 1)

    # Resume completeness (0–10): important sections present
    sections = set(analysis.get("sections", []))
    important_sections = {"EXPERIENCE", "SKILLS", "EDUCATION", "SUMMARY", "PROJECTS",
                          "INTERNSHIP", "INTERNSHIPS"}
    matched_sections = important_sections & sections
    scores["completeness"] = round(len(matched_sections) / 5 * 10, 1)

    # Experience density (0–10): counts full-time AND internship months so
    # students with internships aren't scored zero here.
    exp = analysis.get("experience", {})
    ft_months  = exp.get("full_time_months", 0)
    int_months = exp.get("internship_months", 0)
    # Full-time worth full credit; internship worth half; cap at 60 months (5 yrs)
    weighted_months = ft_months + 0.5 * int_months
    scores["experience_density"] = round(min(weighted_months / 60 * 10, 10), 1)

    quality_total = (
        scores["skill_breadth"] +
        scores["skill_diversity"] +
        scores["completeness"] +
        scores["experience_density"]
    )
    scores["quality_score"] = round(quality_total, 1)

    # ── Job Compatibility (max 40) ────────────────────────────────────────
    if top_match:
        # Required skill match (0–25)
        req_matched = len(top_match.get("matched_required", []))
        req_total   = max(top_match.get("total_required", 1), 1)
        scores["req_skill_match"] = round(req_matched / req_total * 25, 1)

        # Preferred skill match (0–10)
        pref_matched = len(top_match.get("matched_preferred", []))
        pref_total   = max(top_match.get("total_preferred", 1), 1)
        scores["pref_skill_match"] = round(pref_matched / pref_total * 10, 1)

        # Experience level fit (0–5)
        level_str = top_match["profile"].get("experience_level", "")
        ft_years = exp.get("full_time_years", 0)
        # Map level strings to expected year ranges (min, max)
        level_map = {
            "junior": (0, 3), "junior-mid": (0, 4),
            "mid": (2, 6),    "mid-senior": (3, 8),
            "senior": (5, 20), "lead": (7, 20),
        }
        expected_min, expected_max = (0, 20)
        for key, rng in level_map.items():
            if key in level_str.lower():
                expected_min, expected_max = rng
                break
        if ft_years >= expected_min:
            scores["exp_level_fit"] = 5.0
        elif expected_min > 0:
            scores["exp_level_fit"] = round(ft_years / expected_min * 5, 1)
        else:
            scores["exp_level_fit"] = 5.0
    else:
        scores["req_skill_match"] = 0.0
        scores["pref_skill_match"] = 0.0
        scores["exp_level_fit"] = 0.0

    compat_total = (
        scores["req_skill_match"] +
        scores["pref_skill_match"] +
        scores["exp_level_fit"]
    )
    scores["compatibility_score"] = round(compat_total, 1)

    # ── Overall (max 100) ────────────────────────────────────────────────
    scores["total"] = round(min(quality_total + compat_total, 100), 1)

    return scores
