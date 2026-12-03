import re

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class MatchingService:

    def __init__(self):
        # Load the model once, not for every API request.
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        self.skill_threshold = 0.55
        self.education_threshold = 0.55

        self.weights = {
            "skills": 50,
            "education": 20,
            "experience": 20,
            "preferences": 10
        }

    def similarity(self, text1: str, text2: str) -> float:
        embeddings = self.model.encode([text1, text2])

        score = cosine_similarity(
            [embeddings[0]],
            [embeddings[1]]
        )[0][0]

        return max(0.0, float(score))

    def compare_skills(
        self,
        candidate_skills: list[str],
        job_skills: list[str]
    ) -> tuple[float | None, list[dict]]:

        if not job_skills:
            return None, []

        if not candidate_skills:
            gaps = [
                {
                    "type": "skill",
                    "requirement": skill,
                    "message": f"Required skill missing: {skill}"
                }
                for skill in job_skills
            ]
            return 0.0, gaps

        candidate_embeddings = self.model.encode(candidate_skills)
        job_embeddings = self.model.encode(job_skills)

        similarity_matrix = cosine_similarity(
            job_embeddings,
            candidate_embeddings
        )

        scores = []
        gaps = []

        for i, job_skill in enumerate(job_skills):
            best_score = float(similarity_matrix[i].max())
            best_score = max(0.0, best_score)

            scores.append(best_score)

            if best_score < self.skill_threshold:
                gaps.append({
                    "type": "skill",
                    "requirement": job_skill,
                    "message": f"Required skill missing: {job_skill}"
                })

        return sum(scores) / len(scores), gaps

    def compare_education(
        self,
        candidate_education: str | None,
        job_education: str | None
    ) -> tuple[float | None, list[dict]]:

        if not job_education:
            return None, []

        if not candidate_education:
            return 0.0, [{
                "type": "education",
                "requirement": job_education,
                "message": f"Required education not provided: {job_education}"
            }]

        score = self.similarity(
            candidate_education,
            job_education
        )

        gaps = []

        if score < self.education_threshold:
            gaps.append({
                "type": "education",
                "requirement": job_education,
                "message": (
                    f"Education requirement may not be met. "
                    f"Required: {job_education}"
                )
            })

        return score, gaps

    @staticmethod
    def extract_minimum_experience(experience: str | None) -> float | None:
        if not experience:
            return None

        text = experience.lower()

        if any(term in text for term in [
            "fresher", "freshers", "no experience", "entry-level"
        ]):
            return 0.0

        match = re.search(
            r"(\d+(?:\.\d+)?)\s*(?:\+|or more)?\s*(?:years?|yrs?)",
            text
        )

        if match:
            return float(match.group(1))

        return None

    def compare_experience(
        self,
        candidate_experience: float | None,
        job_experience: str | None
    ) -> tuple[float | None, list[dict]]:

        minimum_years = self.extract_minimum_experience(job_experience)

        # Skip if the job's experience requirement cannot be interpreted.
        if minimum_years is None:
            return None, []

        if candidate_experience is None:
            return 0.0, [{
                "type": "experience",
                "requirement": job_experience,
                "message": "Add your experience in your candidate profile."
            }]

        if candidate_experience >= minimum_years:
            return 1.0, []

        return (
            candidate_experience / minimum_years
            if minimum_years > 0 else 1.0,
            [{
                "type": "experience",
                "requirement": job_experience,
                "message": (
                    f"Experience gap: job requires {minimum_years:g} years, "
                    f"but your profile has {candidate_experience:g} years."
                )
            }]
        )

    @staticmethod
    def normalize_value(value: str | None) -> str | None:
        if not value:
            return None

        value = value.lower().strip()

        aliases = {
            "work from home": "remote",
            "wfh": "remote",
            "on-site": "onsite",
            "on site": "onsite",
            "office-based": "onsite",
            "full time": "full-time",
            "part time": "part-time"
        }

        return aliases.get(value, value)

    def compare_preferences(
        self,
        candidate: object,
        job: dict
    ) -> tuple[float | None, list[dict]]:

        comparisons = []
        gaps = []

        preference_pairs = [
            (
                "preferred_work_mode",
                "work_mode",
                "work mode"
            ),
            (
                "preferred_employment_type",
                "employment_type",
                "employment type"
            )
        ]

        for candidate_field, job_field, label in preference_pairs:
            candidate_value = self.normalize_value(
                getattr(candidate, candidate_field, None)
            )
            job_value = self.normalize_value(job.get(job_field))

            # An unspecified preference or job requirement is not a mismatch.
            if not candidate_value or not job_value:
                continue

            is_match = candidate_value == job_value
            comparisons.append(1.0 if is_match else 0.0)

            if not is_match:
                gaps.append({
                    "type": "preference",
                    "requirement": job.get(job_field),
                    "message": (
                        f"Preference mismatch: job requires {job.get(job_field)}, "
                        f"but your preference is {getattr(candidate, candidate_field)}."
                    )
                })

        if not comparisons:
            return None, []

        return sum(comparisons) / len(comparisons), gaps

    def analyze(
        self,
        candidate,
        job: dict
    ) -> dict:

        skill_score, skill_gaps = self.compare_skills(
            candidate.skills,
            job.get("skills", [])
        )

        education_score, education_gaps = self.compare_education(
            candidate.education,
            job.get("education")
        )

        experience_score, experience_gaps = self.compare_experience(
            candidate.experience_years,
            job.get("experience")
        )

        preference_score, preference_gaps = self.compare_preferences(
            candidate,
            job
        )

        scores = {
            "skills": skill_score,
            "education": education_score,
            "experience": experience_score,
            "preferences": preference_score
        }

        # Only include categories that can actually be evaluated.
        available_scores = {
            category: score
            for category, score in scores.items()
            if score is not None
        }

        if available_scores:
            total_weight = sum(
                self.weights[category]
                for category in available_scores
            )

            overall_score = sum(
                score * self.weights[category]
                for category, score in available_scores.items()
            ) / total_weight

            overall_score = round(overall_score * 100, 2)
        else:
            overall_score = None

        return {
            "overall_match_percentage": overall_score,
            "key_gaps": (
                skill_gaps
                + education_gaps
                + experience_gaps
                + preference_gaps
            )
        }