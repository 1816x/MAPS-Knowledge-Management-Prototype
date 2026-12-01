"""Grounded RAG chatbot for the Aster Systems knowledge base.

The retrieval layer ranks the local corpus with TF-IDF and cosine similarity.
The answer layer composes a traceable response from those retrieved passages.
It intentionally refuses to invent an answer when the evidence is weak.
"""
from __future__ import annotations

import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

HERE = Path(__file__).resolve().parent
DEFAULT_CORPUS = HERE.parent / "Activity3" / "corpus.csv"
MIN_EVIDENCE_SCORE = 0.045

@dataclass(frozen=True)
class Source:
    """A corpus row returned as grounding evidence."""
    id: str
    title: str
    text: str
    category: str
    score: float


def clean_text(value: str) -> str:
    """Normalize whitespace and punctuation without removing useful terms."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", value.lower())).strip()


class AsterRAG:
    """Small local RAG pipeline: retrieve evidence then compose an answer."""
    def __init__(self, corpus_path: Path = DEFAULT_CORPUS) -> None:
        with Path(corpus_path).open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        required = {"id", "title", "text", "category"}
        if not rows or not required.issubset(rows[0]):
            raise ValueError("Corpus must contain id, title, text and category columns.")
        self.documents = rows
        # Titles receive a small repeat so short questions can retrieve them reliably.
        documents_for_index = [f"{row['title']} {row['title']} {row['text']}" for row in rows]
        self.vectorizer = TfidfVectorizer(preprocessor=clean_text, stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(documents_for_index)

    def retrieve(self, question: str, top_k: int = 4) -> list[Source]:
        """Return the strongest evidence passages for a natural-language question."""
        if not clean_text(question):
            raise ValueError("Please enter a question.")
        query = self.vectorizer.transform([question])
        scores = cosine_similarity(query, self.matrix).ravel()
        order = np.argsort(-scores)[:top_k]
        return [Source(
            id=self.documents[i]["id"], title=self.documents[i]["title"],
            text=self.documents[i]["text"], category=self.documents[i]["category"],
            score=float(scores[i])
        ) for i in order if scores[i] > 0]

    @staticmethod
    def _summary(text: str, limit: int = 300) -> str:
        """Make a readable evidence excerpt, never adding facts not in the corpus."""
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) <= limit:
            return text
        cut = text[:limit].rsplit(" ", 1)[0]
        return cut + "…"

    def answer(self, question: str, top_k: int = 4) -> tuple[str, list[Source]]:
        """Ground a concise answer in retrieved sources and expose those sources."""
        sources = self.retrieve(question, top_k=top_k)
        if not sources or sources[0].score < MIN_EVIDENCE_SCORE:
            return ("I could not find enough evidence in the Aster Systems knowledge base to answer that. "
                    "Try naming the incident, system, procedure, or document type.", sources)
        q = question.lower()
        # If the question explicitly names a retrieved document, answer from it.
        # Ranking is still shown unchanged in the evidence panel.
        first = next((source for source in sources if source.title.lower() in q), sources[0])
        if any(phrase in q for phrase in ["related documents", "related", "recommend", "documents exist"]):
            titles = "; ".join(f"{s.id} — {s.title}" for s in sources)
            reply = f"The closest related documents are: {titles}. "
            reply += f"The strongest match is {first.id}, which states: {self._summary(first.text, 190)}"
        elif "what is" in q and ("document" in q or first.title.lower() in q):
            reply = f"{first.id} — {first.title} is a {first.category.lower()} document. "
            reply += self._summary(first.text, 310)
        else:
            reply = f"Based on {first.id} — {first.title}: {self._summary(first.text, 330)}"
            other_sources = [source for source in sources if source.id != first.id]
            if other_sources:
                related = "; ".join(f"{s.id} — {s.title}" for s in other_sources)
                reply += f" Related evidence: {related}."
        return reply, sources


def main() -> None:
    parser = argparse.ArgumentParser(description="Query the Aster Systems local RAG chatbot.")
    parser.add_argument("question", nargs="?", help="Natural-language question.")
    parser.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    question = args.question or input("Question: ").strip()
    bot = AsterRAG()
    reply, sources = bot.answer(question, args.top_k)
    print("Question:", question)
    print("Answer:", reply)
    print("Sources:")
    for source in sources:
        print(f"- {source.id} | {source.score:.4f} | {source.title}")

if __name__ == "__main__":
    main()
