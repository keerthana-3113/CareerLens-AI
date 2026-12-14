"""Quick smoke test for all core modules."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.parser import clean_text
from core.extractor import analyze_resume
from core.matcher import JobMatcher
from core.recommender import analyze_skill_gap, compute_resume_score, recommend_career_paths
from core.report import generate_report

sample = """
John Smith | john@example.com | 555-1234
SUMMARY
Experienced Data Scientist with 5 years of experience in machine learning and Python.
SKILLS
Python, pandas, numpy, scikit-learn, TensorFlow, SQL, docker, git, AWS, data visualization, statistics
EXPERIENCE
Senior Data Scientist at Acme Corp (2019-2024)
Built classification and regression models using scikit-learn and TensorFlow.
Deployed models to AWS using Docker containers.
EDUCATION
M.Sc. Computer Science, 2019
"""

print("=== Extractor ===")
analysis = analyze_resume(sample)
print(f"Skills found: {len(analysis['skills'])} -> {analysis['skills'][:6]}")
print(f"Years exp: {analysis['years_experience']}")
print(f"Education: {analysis['education']}")
print(f"Categories: {list(analysis['skill_categories'].keys())}")

print("\n=== Matcher ===")
matcher = JobMatcher()
matches = matcher.match(sample, analysis["skills"], top_n=5)
print("Top 3 job matches:")
for m in matches[:3]:
    title = m["profile"]["title"]
    score = m["score"]
    print(f"  {title}: {score}%")

print("\n=== Scorer ===")
scores = compute_resume_score(analysis, matches[0])
print(f"Resume scores: {scores}")

print("\n=== Skill Gap ===")
gap = analyze_skill_gap(analysis["skills"], matches[0]["profile"])
print(f"Gap for {gap['job_title']} - Readiness: {gap['readiness_pct']}%")
print(f"Missing required: {gap['missing_required'][:4]}")

print("\n=== Career Paths ===")
paths = recommend_career_paths(matches, matcher.profiles)
for p in paths:
    path_str = " -> ".join(s["title"] for s in p["path"])
    print(f"  {path_str}")

print("\n=== PDF Report ===")
pdf_bytes = generate_report(
    analysis=analysis,
    matches=matches,
    gap_analysis=gap,
    scores=scores,
    career_paths=paths,
)
print(f"PDF size: {len(pdf_bytes):,} bytes")
assert len(pdf_bytes) > 3_000, "PDF too small — likely failed"

print("\nALL CHECKS PASSED")
