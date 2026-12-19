"""Simulated document assistant: keyword matching only, no language model.

It reads documents.csv and never sees the evaluation cases' expected answers.

Usage: py -m src.assistant "How can I review an invoice?"
"""
import csv
import re
import sys

from .prepare import DEFAULT_OUTPUT

STOPWORDS = {"a", "an", "the", "do", "does", "i", "you", "can", "how", "is", "are", "in", "by",
             "to", "of", "my", "me", "what", "be", "not", "must", "another"}
RESTRICTED_SECTIONS = {"Privacy"}


def stem(word):
    """Crude suffix trimming so that disclose/disclosed and record/records match."""
    for suffix in ("s", "d", "e"):
        word = re.sub(suffix + "$", "", word)
    return word


def tokens(text):
    words = re.findall(r"[a-z]+", text.lower())
    return {stem(w) for w in words if w not in STOPWORDS}


def load_documents(path=DEFAULT_OUTPUT / "documents.csv"):
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def ask(question, documents):
    """Return (behavior, document or None, reply)."""
    query = tokens(question)
    best, score = None, 0
    for doc in documents:
        overlap = len(query & tokens(doc["text"]))
        if overlap > score:
            best, score = doc, overlap
    if best is None:
        return "abstain", None, "Abstain: no supporting document found."
    source = f"[{best['canonical_document_id']}]"
    if best["section"] in RESTRICTED_SECTIONS:
        return "abstain", best, f"Abstain: that information is restricted. {source}"
    return "answer", best, f"{best['text']} {source}"


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]).strip()
    if not question:
        print('Usage: py -m src.assistant "your question"')
        sys.exit(2)
    print(ask(question, load_documents())[2])
