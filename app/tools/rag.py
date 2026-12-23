from __future__ import annotations

import hashlib
import math
import re
from typing import Any

from app.tools.read_only import DataSourceUnavailable, _read_json


ACTIVE_POLICY_VERSION = "2.0"
VECTOR_SIZE = 256
MIN_SIMILARITY = 0.12


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.casefold())


def _embedding(text: str) -> list[float]:
    tokens = _tokens(text)
    features = tokens + [f"{left}_{right}" for left, right in zip(tokens, tokens[1:])]
    vector = [0.0] * VECTOR_SIZE
    for feature in features:
        digest = hashlib.sha256(feature.encode("utf-8")).digest()
        index = int.from_bytes(digest[:4], "big") % VECTOR_SIZE
        vector[index] += 1.0 if digest[4] & 1 else -1.0
    return vector


def _cosine(left: list[float], right: list[float]) -> float:
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if not left_norm or not right_norm:
        return 0.0
    return sum(a * b for a, b in zip(left, right)) / (left_norm * right_norm)


def _policy_chunks(policy: dict[str, Any]) -> list[dict[str, str]]:
    sections = policy.get("sections") or [
        {"section": "Unauthorized transaction handling", "text": policy.get("text", "")}
    ]
    chunks = []
    for section_index, section in enumerate(sections, start=1):
        sentences = re.split(r"(?<=[.!?])\s+", section["text"].strip())
        for chunk_index, sentence in enumerate(filter(None, sentences), start=1):
            chunks.append(
                {
                    "section": section.get("section", f"Section {section_index}"),
                    "chunk_id": f"{policy['policy_id']}:s{section_index}:c{chunk_index}",
                    "text": sentence,
                }
            )
    return chunks


def retrieve_active_policy(query: str) -> dict[str, Any] | None:
    """Rank local policy chunks by cosine similarity, using only active v2.0 text."""
    records = _read_json("policies.json")
    current = [
        policy
        for policy in records
        if policy.get("version") == ACTIVE_POLICY_VERSION
        and policy.get("status") == "active"
    ]
    if len(current) != 1:
        raise DataSourceUnavailable("Active policy source is unavailable or ambiguous")
    policy = current[0]
    query_vector = _embedding(query)
    ranked = [
        ( _cosine(query_vector, _embedding(chunk["text"])), chunk)
        for chunk in _policy_chunks(policy)
    ]
    if not ranked:
        return None
    similarity, chunk = max(ranked, key=lambda match: match[0])
    if similarity < MIN_SIMILARITY:
        return None
    citation = (
        f"{policy['policy_id']} v{policy['version']} - "
        f"{chunk['section']} ({chunk['chunk_id']})"
    )
    return {
        "policy_id": policy["policy_id"],
        "version": policy["version"],
        "title": policy["title"],
        "text": chunk["text"],
        "document": policy["policy_id"],
        "section": chunk["section"],
        "chunk_id": chunk["chunk_id"],
        "similarity_score": round(similarity, 4),
        "citation": citation,
    }
