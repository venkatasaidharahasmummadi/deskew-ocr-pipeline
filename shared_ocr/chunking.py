"""Zero-dependency overlapping text chunker for RAG & embedding pipelines."""
from __future__ import annotations

import re
from typing import Any, Dict, List


def chunk_text(
    text: str,
    chunk_chars: int = 800,
    overlap_chars: int = 120,
) -> List[Dict[str, Any]]:
    """Split OCR output into overlapping chunks while preferring line/word boundaries.

    Returns a list of dicts with ``index``, ``start_char``, ``end_char``, and ``text``
    so downstream embedding and citation pipelines can trace spans back to the source.
    """
    if chunk_chars <= 0:
        raise ValueError("chunk_chars must be positive")
    if overlap_chars < 0 or overlap_chars >= chunk_chars:
        raise ValueError("overlap_chars must be in [0, chunk_chars)")

    normalized = re.sub(r"\r\n?", "\n", str(text or "")).strip()
    if not normalized:
        return []

    chunks: List[Dict[str, Any]] = []
    n = len(normalized)
    start = 0
    idx = 0

    while start < n:
        target_end = min(n, start + chunk_chars)
        end = target_end

        if target_end < n:
            # Prefer breaking on a paragraph, line, sentence, or space boundary in the back half
            min_break = start + max(1, chunk_chars // 2)
            window = normalized[min_break:target_end]
            for sep in ("\n\n", "\n", ". ", " "):
                pos = window.rfind(sep)
                if pos != -1:
                    end = min_break + pos + (1 if sep == ". " else 0)
                    break

        piece = normalized[start:end].strip()
        if piece:
            chunks.append({
                "index": idx,
                "start_char": start,
                "end_char": end,
                "text": piece,
            })
            idx += 1

        if end >= n:
            break

        next_start = max(start + 1, end - overlap_chars)
        # Snap overlap start forward to a clean word boundary when possible
        while next_start < end and not normalized[next_start - 1].isspace() and normalized[next_start].isalnum():
            next_start += 1
        start = next_start

    return chunks
