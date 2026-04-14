from dataclasses import dataclass
from math import log, sqrt
from collections import Counter

from app.document_parser import clean_text
from app.models import Template


@dataclass
class TemplateScore:
    template: Template
    similarity: float


def find_similar_templates(
    uploaded_text: str,
    templates: list[Template],
    top_n: int = 3,
) -> list[TemplateScore]:
    if not uploaded_text.strip() or not templates:
        return []

    documents = [clean_text(template.extracted_text) for template in templates]
    query = clean_text(uploaded_text)
    all_documents = documents + [query]
    vectors = _tfidf_vectors(all_documents)
    query_vector = vectors[-1]

    ranked = [
        TemplateScore(
            template=template,
            similarity=round(_cosine_similarity(query_vector, vector) * 100, 2),
        )
        for template, vector in zip(templates, vectors[:-1])
    ]
    ranked.sort(key=lambda item: item.similarity, reverse=True)
    return ranked[:top_n]


def _tfidf_vectors(documents: list[str]) -> list[dict[str, float]]:
    tokenized_documents = [_tokens(document) for document in documents]
    document_count = len(tokenized_documents)
    document_frequency: Counter[str] = Counter()

    for tokens in tokenized_documents:
        document_frequency.update(set(tokens))

    vectors: list[dict[str, float]] = []
    for tokens in tokenized_documents:
        term_frequency = Counter(tokens)
        total_terms = len(tokens) or 1
        vector: dict[str, float] = {}

        for term, count in term_frequency.items():
            tf = count / total_terms
            idf = log((document_count + 1) / (document_frequency[term] + 1)) + 1
            vector[term] = tf * idf

        vectors.append(vector)

    return vectors


def _tokens(text: str) -> list[str]:
    words = [word for word in text.split() if len(word) > 2 and word not in STOP_WORDS]
    bigrams = [f"{words[index]} {words[index + 1]}" for index in range(len(words) - 1)]
    return words + bigrams


def _cosine_similarity(first: dict[str, float], second: dict[str, float]) -> float:
    if not first or not second:
        return 0.0

    common_terms = set(first) & set(second)
    dot_product = sum(first[term] * second[term] for term in common_terms)
    first_norm = sqrt(sum(value * value for value in first.values()))
    second_norm = sqrt(sum(value * value for value in second.values()))

    if first_norm == 0 or second_norm == 0:
        return 0.0

    return dot_product / (first_norm * second_norm)


STOP_WORDS = {
    "the",
    "and",
    "for",
    "with",
    "this",
    "that",
    "from",
    "are",
    "was",
    "were",
    "has",
    "have",
    "had",
    "you",
    "your",
    "not",
    "but",
    "all",
    "any",
    "can",
    "will",
    "shall",
    "between",
    "into",
    "than",
    "then",
    "there",
    "their",
    "they",
    "them",
    "his",
    "her",
    "our",
    "its",
}
