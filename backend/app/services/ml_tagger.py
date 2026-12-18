import re
from functools import lru_cache

import pymorphy3
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import Skill

TOKEN_PATTERN = re.compile(r"[a-zA-Zа-яА-ЯёЁ0-9\+\-#]+")


@lru_cache(maxsize=1)
def get_morph_analyzer() -> pymorphy3.MorphAnalyzer:
    return pymorphy3.MorphAnalyzer()


@lru_cache(maxsize=4096)
def lemmatize_token(token: str) -> str:
    lower = token.lower()
    if any("а" <= ch <= "я" or ch == "ё" for ch in lower):
        return get_morph_analyzer().parse(lower)[0].normal_form
    return lower


def preprocess_text(text: str) -> str:
    tokens = TOKEN_PATTERN.findall(text)
    lemmas = [lemmatize_token(tok) for tok in tokens if len(tok) > 1]
    return " ".join(lemmas)


class SkillAutoTagger:
    def __init__(self) -> None:
        self._skills: list[Skill] = []
        self._vectorizer: TfidfVectorizer | None = None
        self._tfidf_matrix = None

    def fit(self, skills: list[Skill]) -> None:
        self._skills = skills
        if not skills:
            self._vectorizer = None
            self._tfidf_matrix = None
            return

        corpus = [preprocess_text(f"{s.name} {s.keywords}") for s in skills]
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
        self._tfidf_matrix = self._vectorizer.fit_transform(corpus)

    def suggest(
        self,
        text: str,
        db: Session,
        top_k: int = 5,
        threshold: float = 0.08,
    ) -> list[dict]:
        skills = list(db.scalars(select(Skill).order_by(Skill.id)).all())
        if not skills:
            return []

        if self._vectorizer is None or len(skills) != len(self._skills):
            self.fit(skills)

        processed_query = preprocess_text(text)
        if not processed_query.strip() or self._vectorizer is None or self._tfidf_matrix is None:
            return []

        query_vec = self._vectorizer.transform([processed_query])
        scores = cosine_similarity(query_vec, self._tfidf_matrix).flatten()

        ranked_indices = scores.argsort()[::-1]
        suggestions = []
        for idx in ranked_indices:
            score = float(scores[idx])
            if score < threshold:
                break
            skill = self._skills[idx]
            suggestions.append(
                {
                    "skill_id": skill.id,
                    "skill_name": skill.name,
                    "category": skill.category,
                    "confidence": round(score, 4),
                }
            )
            if len(suggestions) >= top_k:
                break

        return suggestions


auto_tagger = SkillAutoTagger()