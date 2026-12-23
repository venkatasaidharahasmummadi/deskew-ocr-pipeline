"""Synthetic tilt-angle & spacing benchmark for shared_ocr.layout.reconstruct_lines.

Run:
    python scripts/benchmark_layout.py

Reports exact line-order accuracy and average runtime across page skew angles
from 0 to 12 degrees. Note: this benchmarks the geometric line reconstructor on
synthetic word boxes; real-world scan accuracy also depends on the OCR engine.
"""
from __future__ import annotations

import math
import os
import sys
import time
from typing import List, Dict, Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from shared_ocr.layout import reconstruct_lines

SAMPLE_LINES = [
    "Database normalization reduces duplicate data across relational tables",
    "First normal form enforces atomic values inside every single column",
    "Second normal form removes partial dependencies on composite keys",
    "Third normal form eliminates transitive dependencies between fields",
    "Foreign keys maintain referential integrity across linked entities",
    "Indexes speed up read queries while adding slight write overhead",
]


def build_tilted_words(lines: List[str], angle_deg: float, line_gap: float = 48.0) -> List[Dict[str, Any]]:
    img_w, img_h = 1400.0, 900.0
    cx0, cy0 = img_w / 2.0, img_h / 2.0
    rad = math.radians(angle_deg)
    words: List[Dict[str, Any]] = []
    for li, line in enumerate(lines):
        base_y = 140.0 + li * line_gap
        x = 120.0
        for wi, txt in enumerate(line.split()):
            h = 24.0
            w = max(20.0, len(txt) * 11.5)
            dx, dy = (x + w / 2.0) - cx0, (base_y + h / 2.0) - cy0
            rx = cx0 + dx * math.cos(rad) - dy * math.sin(rad) - w / 2.0
            ry = cy0 + dx * math.sin(rad) + dy * math.cos(rad) - h / 2.0
            # Simulate mis-assigned raw line_id on occasional words
            raw_lid = li + (1 if (li == 1 and wi == 3) else 0)
            words.append({
                "text": txt,
                "x": round(rx, 1),
                "y": round(ry, 1),
                "w": round(w, 1),
                "h": h,
                "line_id": raw_lid,
                "word_id": wi,
            })
            x += w + 18.0
    return words


def main() -> None:
    angles = [0.0, 1.5, 3.0, 5.0, 7.0, 9.0, 12.0]
    iterations = 20
    print(f"{'Angle':>8} | {'Exact Line Match':>18} | {'Avg Time (ms)':>14} | {'Detected Angle':>15}")
    print("-" * 65)
    for ang in angles:
        words = build_tilted_words(SAMPLE_LINES, ang)
        exact = 0
        t0 = time.perf_counter()
        last_diag: Dict[str, Any] = {}
        for _ in range(iterations):
            res = reconstruct_lines(words, text_angle=ang, img_width=1400, img_height=900, mode="auto", max_passes=4)
            if res["text"].splitlines() == SAMPLE_LINES:
                exact += 1
            last_diag = res["diagnostics"]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0 / iterations
        det = last_diag.get("skew_angle_deg", 0.0)
        print(f"{ang:7.1f}° | {exact:>7}/{iterations:<10} | {elapsed_ms:14.2f} | {det:14.2f}°")


if __name__ == "__main__":
    main()
