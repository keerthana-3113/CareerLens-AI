"""
TF-IDF based job matching engine.
Computes similarity between a resume and job profiles.
"""

import json
import os
from typing import Dict, List, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def load_job_profiles(data_path: str = None) -> List[Dict]:
    """Load job profiles from the JSON data file."""
    if data_path is None:
        here = os.path.dirname(os.path.abspath(__file__))
        data_path = os.path.join(here, "..", "data", "job_profiles.json")
    with open(data_path, "r", encoding="utf-8") as f:
        return json.load(f)


def build_job_corpus(profiles: List[Dict]) -> List[str]:
    """
    Build a text representation for each job profile.
    Combines title, description, and skills into one document.
    Skills are repeated to give them more weight.
    """
    documents = []
    for p in profiles:
        skills_text = " ".join(p.get("required_skills", []) + p.get("preferred_skills", []))
        # Repeat skills twice to boost their TF-IDF weight
        doc = f"{p['title']} {p['description']} {skills_text} {skills_text}"
        documents.append(doc.lower())
    return documents


def build_resume_document(resume_text: str, extracted_skills: List[str]) -> str:
    """
    Build the resume document for TF-IDF matching.
    Combine raw text with extracted skills (repeated for weight).
    """
    skills_text = " ".join(extracted_skills)
    return f"{resume_text} {skills_text} {skills_text}".lower()


class JobMatcher:
    """TF-IDF job matcher. Fit once, query many times."""

    def __init__(self, profiles: List[Dict] = None):
        self.profiles = profiles or load_job_profiles()
        self.corpus = build_job_corpus(self.profiles)
        self._vectorizer = TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 3),
            min_df=1,
            max_df=0.95,
            sublinear_tf=True,
            stop_words="english",
        )
        self._job_matrix = self._vectorizer.fit_transform(self.corpus)

    def match(self, resume_text: str, extracted_skills: List[str], top_n: int = 10) -> List[Dict]:
        """
        Match a resume against all job profiles.
        Returns the top_n matches sorted by descending similarity score.
        """
        resume_doc = build_resume_document(resume_text, extracted_skills)
        resume_vec = self._vectorizer.transform([resume_doc])
        similarities = cosine_similarity(resume_vec, self._job_matrix).flatten()

        # Also compute a skill-overlap score
        skill_overlap_scores = self._compute_skill_overlap(extracted_skills)

        # Blend TF-IDF (60%) and skill overlap (40%)
        blended = 0.6 * similarities + 0.4 * skill_overlap_scores

        # Get top indices
        top_indices = np.argsort(blended)[::-1][:top_n]

        results = []
        for idx in top_indices:
            profile = self.profiles[idx]
            tfidf_score = float(similarities[idx])
            overlap_score = float(skill_overlap_scores[idx])
            final_score = float(blended[idx])

            matched_required, missing_required = self._skill_overlap(
                extracted_skills, profile["required_skills"]
            )
            matched_preferred, missing_preferred = self._skill_overlap(
                extracted_skills, profile["preferred_skills"]
            )

            results.append({
                "profile": profile,
                "score": round(final_score * 100, 1),
                "tfidf_score": round(tfidf_score * 100, 1),
                "skill_match_pct": round(overlap_score * 100, 1),
                "matched_required": matched_required,
                "missing_required": missing_required,
                "matched_preferred": matched_preferred,
                "missing_preferred": missing_preferred,
                "total_required": len(profile["required_skills"]),
                "total_preferred": len(profile["preferred_skills"]),
            })

        return results

    def _compute_skill_overlap(self, resume_skills: List[str]) -> np.ndarray:
        """
        Compute normalized skill overlap score for each job profile.
        Score = matched_required / total_required (capped at 1).
        """
        resume_set = set(s.lower() for s in resume_skills)
        scores = []
        for profile in self.profiles:
            required = [s.lower() for s in profile["required_skills"]]
            preferred = [s.lower() for s in profile["preferred_skills"]]
            if not required:
                scores.append(0.0)
                continue
            req_match = sum(1 for s in required if s in resume_set)
            pref_match = sum(1 for s in preferred if s in resume_set)
            # Required skills weighted 70%, preferred 30%
            score = 0.7 * (req_match / len(required)) + 0.3 * (pref_match / max(len(preferred), 1))
            scores.append(min(score, 1.0))
        return np.array(scores)

    def _skill_overlap(
        self, resume_skills: List[str], job_skills: List[str]
    ) -> Tuple[List[str], List[str]]:
        """Return (matched, missing) skill lists."""
        resume_set = set(s.lower() for s in resume_skills)
        matched = [s for s in job_skills if s.lower() in resume_set]
        missing = [s for s in job_skills if s.lower() not in resume_set]
        return matched, missing
