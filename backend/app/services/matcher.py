from dataclasses import dataclass

from app.models.entities import User

W_SKILLS = 0.65
W_GOAL = 0.20
W_TZ = 0.15


@dataclass
class MatchedSkillDetail:
    skill_id: int
    skill_name: str
    category: str
    mentee_level: int
    mentor_level: int
    fit_coefficient: float  # 1.0, 0.5 или 0.0


@dataclass
class MatchScoreResult:
    total_score: float
    skills_score: float
    goal_score: float
    tz_score: float
    tz_diff: int
    matched_skills: list[MatchedSkillDetail]


def calculate_match(mentee: User, mentor: User) -> MatchScoreResult:
    mentee_skills = {us.skill_id: us for us in mentee.skills if us.skill is not None}
    mentor_skills = {us.skill_id: us for us in mentor.skills if us.skill is not None}

    matched_details: list[MatchedSkillDetail] = []
    g_sum = 0.0

    for skill_id, m_us in mentee_skills.items():
        if skill_id in mentor_skills:
            v_us = mentor_skills[skill_id]
            diff = v_us.level - m_us.level
            if diff >= 1:
                g_val = 1.0
            elif diff == 0:
                g_val = 0.5
            else:
                g_val = 0.0

            g_sum += g_val
            matched_details.append(
                MatchedSkillDetail(
                    skill_id=skill_id,
                    skill_name=m_us.skill.name,
                    category=m_us.skill.category,
                    mentee_level=m_us.level,
                    mentor_level=v_us.level,
                    fit_coefficient=g_val,
                )
            )

    skills_score = (g_sum / len(mentee_skills)) if mentee_skills else 0.0
    skills_score = min(1.0, max(0.0, skills_score))

    goal_score = 1.0 if (mentee.goal and mentor.goal and mentee.goal == mentor.goal) else 0.3

    tz_diff = abs(mentee.timezone_offset - mentor.timezone_offset)
    tz_score = max(0.0, 1.0 - (tz_diff / 12.0))

    total = W_SKILLS * skills_score + W_GOAL * goal_score + W_TZ * tz_score

    matched_details.sort(key=lambda x: (-x.fit_coefficient, x.skill_name))

    return MatchScoreResult(
        total_score=round(total, 4),
        skills_score=round(skills_score, 4),
        goal_score=round(goal_score, 4),
        tz_score=round(tz_score, 4),
        tz_diff=tz_diff,
        matched_skills=matched_details,
    )