import json

from backend.app.utils.database import get_connection
from backend.app.schemas.candidate import CandidateProfile


def save_candidate_profile(profile: CandidateProfile):
    profile_data = json.dumps(profile.model_dump())

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO candidate_profiles (id, profile_data)
            VALUES (1, ?)
            ON CONFLICT(id)
            DO UPDATE SET
                profile_data = excluded.profile_data,
                updated_at = CURRENT_TIMESTAMP
        """, (profile_data,))

    return profile


def get_candidate_profile():
    with get_connection() as connection:
        result = connection.execute("""
            SELECT profile_data
            FROM candidate_profiles
            WHERE id = 1
        """).fetchone()

    if result is None:
        return None

    return CandidateProfile(**json.loads(result["profile_data"]))