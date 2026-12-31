"""Shared reusable OCR package v2.1 (reused by CheckMate and PlagGuard)."""
from .chunking import chunk_text
from .layout import reconstruct_lines
from .pipeline import OcrPipeline, OcrToken, OcrSummary

__all__ = ["OcrPipeline", "OcrToken", "OcrSummary", "reconstruct_lines", "chunk_text"]
