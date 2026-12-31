# deskew-ocr-pipeline (`shared_ocr` v2.1)

A lightweight Python package for **geometric OCR line reconstruction**, **cross-platform OCR fallback**, and **general OCR token-anomaly flagging** with zero mandatory runtime dependencies.

Extracted as a standalone package so **[CheckMate](https://github.com/venkatasaidharahasmummadi/ai-exam-evaluator-checkmate)** and **[PlagGuard](https://github.com/venkatasaidharahasmummadi/ocr-plagiarism-collusion-detector)** share one canonical codebase instead of maintaining separate forks.

## Features

- **Cross-platform OCR adapters** (`shared_ocr/pipeline.py`):
  1. **Windows Native OCR** (`win_ocr.ps1`) with bitmap deskew and contrast boost
  2. **Tesseract CLI** (`tesseract` binary on Linux/macOS/Docker — no extra pip packages required)
  3. **Optional `pytesseract + Pillow`** fallback when installed
- **Multi-pass geometric row verifier** (`shared_ocr/layout.py`): estimates page skew angle, de-rotates word bounding boxes, attaches tiny punctuation, supports 2-column reading order, and flags borderline words.
- **Configurable anomaly flagging**: combines OCR engine confidence, mixed digit/letter detection, repeated-character/symbol checks, `rn → m` heuristics, and canonical glyph-skeleton + `difflib` matching against an editable `lexicon.json`.
- **RAG-ready overlapping chunking** (`shared_ocr/chunking.py`): splits OCR output into boundary-aware overlapping chunks with character span offsets (`index`, `start_char`, `end_char`, `text`) for downstream embedding and citation pipelines.

## Installation

```bash
pip install -e .
# Optional Pillow + pytesseract fallback:
pip install -e ".[pillow]"
```

## Usage

```python
from shared_ocr import OcrPipeline

ocr = OcrPipeline(confidence_threshold=0.72)
tokens = ocr.tokenize_and_flag("Normaiization reduces databa5e redundancy [unclear].")
summary = ocr.summarize(tokens)
print(summary.to_dict())

# Optional: chunk verified OCR text for embeddings / RAG ingestion
from shared_ocr import chunk_text
chunks = chunk_text("Long transcribed document text...", chunk_chars=800, overlap_chars=120)
```

## GenAI Roadmap (Planned)
- **PDF page ingestion adapter** — Pair page-level extraction with `chunk_text()` metadata for page-cited RAG answers.
- **Optional embedding example** — Demonstrate vector indexing over OCR chunks (e.g., ChromaDB / FAISS) in a separate optional extra so the core stays zero-dependency.

## Tests & Benchmark

```bash
python -m unittest discover -s tests -v
python scripts/benchmark_layout.py
```

`benchmark_layout.py` measures exact line-order accuracy and latency across synthetic tilt angles from `0°` to `12°` (note: real-world photo accuracy also depends on image quality and the underlying OCR engine).

## License
MIT © Mummadi Venkata Sai Dharahas
