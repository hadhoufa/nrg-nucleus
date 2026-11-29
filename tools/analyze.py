#!/usr/bin/env python3
"""NRG NUCLEUS — analyse locale de logs (lecture seule, aucune dépendance).

Cherche des motifs de crash/ANR/graphismes/permissions dans les .log et .txt
du dossier courant et imprime un score. Ne modifie aucun fichier.
"""
import glob
import re
import sys
from datetime import datetime

MAX_SCORE = 100.0
RULES = [
    (r"FATAL EXCEPTION|ANR in|Force finishing", "❌ CRASH", 25),
    (r"OutOfMemoryError",                       "❌ CRASH", 25),
    (r"EGL_BAD_ALLOC",                          "⚠️ GRAPHICS", 5),
    (r"Permission Denial|SecurityException",    "⚠️ PERMISSION", 5),
]
SKIP = ("requirements",)


def analyze(path):
    """Rend (score, verdict). Le verdict retenu est le plus grave, pas le dernier."""
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    score = MAX_SCORE
    verdict = "✅ HEALTHY"
    worst = 0
    for pattern, label, weight in RULES:
        if re.search(pattern, content, re.IGNORECASE):
            score -= weight
            if weight > worst:
                worst, verdict = weight, label
    return max(0.0, score), verdict


def main():
    files = sorted({p for p in glob.glob("*.log") + glob.glob("*.txt")
                    if not any(s in p for s in SKIP)})
    if not files:
        print("⚠️ No .log or .txt files found. Add one to analyze.")
        return 0
    for path in files:
        print(f"\n--- Analyzing: {path} ---")
        score, verdict = analyze(path)
        print(f"Score: {score:.1f}/100")
        print(f"Verdict: {verdict}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
