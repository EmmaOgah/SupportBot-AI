"""TF-IDF + cosine similarity intent matching engine."""

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from chatbot.preprocess import preprocess

ORDER_CODE_PATTERN = re.compile(r"\b[A-Z]{2,5}-\d{4}-\d{4}\b", re.IGNORECASE)

HUMAN_KEYWORDS = (
    "human", "agent", "representative", "real person", "live person",
    "customer service", "talk to someone", "speak to someone", "support staff",
)


def detect_order_code(text: str) -> Optional[str]:
    match = ORDER_CODE_PATTERN.search(text or "")
    return match.group(0).upper() if match else None


def is_human_request(text: str) -> bool:
    lowered = (text or "").lower()
    return any(keyword in lowered for keyword in HUMAN_KEYWORDS)


@dataclass
class MatchResult:
    matched: bool
    faq_id: Optional[int] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    question: Optional[str] = None
    confidence: float = 0.0
    alternatives: List[Dict[str, Any]] = field(default_factory=list)


class ChatbotEngine:
    def __init__(self, faqs: List[Dict[str, Any]], threshold: float = 0.30):
        self.faqs = faqs
        self.threshold = threshold
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.matrix = None
        self.documents: List[Dict[str, Any]] = []
        self._build()

    @classmethod
    def from_database(cls, threshold: float = 0.30) -> "ChatbotEngine":
        from models.faq import load_knowledge_base

        return cls(load_knowledge_base(), threshold=threshold)

    def _build(self) -> None:
        self.documents = []
        corpus: List[str] = []
        for faq in self.faqs:
            for text in [faq["question"], *faq["patterns"]]:
                processed = preprocess(text)
                if processed:
                    corpus.append(processed)
                    self.documents.append({"faq": faq})
        if not corpus:
            self.vectorizer = None
            self.matrix = None
            return
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2), sublinear_tf=True, min_df=1
        )
        self.matrix = self.vectorizer.fit_transform(corpus)

    def match(self, text: str) -> MatchResult:
        if self.matrix is None or not self.documents:
            return MatchResult(matched=False)

        processed = preprocess(text)
        if not processed:
            return MatchResult(matched=False)

        query_vector = self.vectorizer.transform([processed])
        scores = cosine_similarity(query_vector, self.matrix).flatten()

        best_per_faq: Dict[int, Dict[str, Any]] = {}
        for index, score in enumerate(scores):
            faq = self.documents[index]["faq"]
            current = best_per_faq.get(faq["id"])
            if current is None or score > current["score"]:
                best_per_faq[faq["id"]] = {"score": float(score), "faq": faq}

        ranked = sorted(best_per_faq.values(), key=lambda item: item["score"], reverse=True)
        top = ranked[0]
        alternatives = [
            {
                "faq_id": item["faq"]["id"],
                "question": item["faq"]["question"],
                "score": round(item["score"], 4),
            }
            for item in ranked[1:4]
        ]

        if top["score"] < self.threshold:
            return MatchResult(
                matched=False,
                confidence=round(top["score"], 4),
                alternatives=alternatives,
            )

        faq = top["faq"]
        return MatchResult(
            matched=True,
            faq_id=faq["id"],
            answer=faq["answer"],
            category=faq["category"],
            question=faq["question"],
            confidence=round(top["score"], 4),
            alternatives=alternatives,
        )


def get_engine() -> ChatbotEngine:
    return current_app.extensions["chatbot_engine"]


def reload_engine() -> ChatbotEngine:
    engine = ChatbotEngine.from_database(current_app.config["CONFIDENCE_THRESHOLD"])
    current_app.extensions["chatbot_engine"] = engine
    return engine