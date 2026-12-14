"""Print a side-by-side comparison of all test resumes."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.extractor import analyze_resume
from core.matcher import JobMatcher
from core.recommender import compute_resume_score

matcher = JobMatcher()

resumes = [
    ("Student",     "tests/resume_student.txt"),
    ("Fresher",     "tests/resume_fresher.txt"),
    ("Experienced", "tests/resume_experienced.txt"),
    ("Sample",      "sample_resume.txt"),
]

header = (
    f"{'Resume':<14} {'Experience':<22} {'FT Mo':<8} {'Intern Mo':<10} "
    f"{'Skills':<8} {'Quality/60':<12} {'Compat/40':<12} {'Total/100'}"
)
print(header)
print("-" * len(header))

for name, path in resumes:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    ana     = analyze_resume(text)
    exp     = ana["experience"]
    matches = matcher.match(text, ana["skills"], top_n=3)
    scores  = compute_resume_score(ana, matches[0] if matches else None)

    exp_label = ana["experience_label"]
    ft_mo     = exp["full_time_months"]
    int_mo    = exp["internship_months"]
    skills    = ana["skill_count"]
    q         = scores["quality_score"]
    c         = scores["compatibility_score"]
    t         = scores["total"]

    print(
        f"{name:<14} {exp_label:<22} {ft_mo:<8.0f} {int_mo:<10.0f} "
        f"{skills:<8} {q:<12} {c:<12} {t}"
    )

print()
print("Notes:")
print("  Experience = professional full-time only (education/projects excluded)")
print("  Quality    = skill breadth + diversity + completeness + exp density")
print("  Compat     = required/preferred skill match vs top job + experience level fit")
print("  Total      = Quality + Compat (max 100)")
