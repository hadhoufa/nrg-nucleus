#!/usr/bin/env python3
"""NRG NUCLEUS — analyse locale de logs (lecture seule, aucune dépendance).

Cherche des motifs de crash / ANR / natif / watchdog / mémoire / graphismes /
permissions dans les .log et .txt (récursif), imprime un score par fichier,
et peut échouer si un score passe sous un seuil.
"""
import argparse
import glob
import os
import re
import sys
from datetime import datetime

MAX_SCORE = 100.0
MAX_BYTES = 20 * 1024 * 1024
SKIP_NAMES = ("requirements",)
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}

# (motif, libellé, poids) — le verdict retenu est le plus grave.
RULES = [
    (r"FATAL EXCEPTION|ANR in|Force finishing", "❌ CRASH", 25),
    (r"OutOfMemoryError",                       "❌ CRASH", 25),
    (r"Fatal signal \d+ \(SIG(SEGV|ABRT|BUS|ILL|FPE)\)", "❌ NATIVE CRASH", 30),
    (r"WATCHDOG KILLING SYSTEM PROCESS|Watchdog.*(kill|timeout)", "⚠️ WATCHDOG", 15),
    (r"lowmemorykiller|lmkd.*kill|Out of memory: Kill process", "⚠️ LOW MEMORY", 10),
    (r"EGL_BAD_ALLOC",                          "⚠️ GRAPHICS", 5),
    (r"Permission Denial|SecurityException",    "⚠️ PERMISSION", 5),
]


def find_logs(root="."):
    files = []
    for ext in ("log", "txt"):
        files.extend(glob.glob(os.path.join(root, "**", f"*.{ext}"), recursive=True))
    out = []
    for p in sorted(set(files)):
        parts = set(os.path.normpath(p).split(os.sep))
        if parts & SKIP_DIRS:
            continue
        if any(s in os.path.basename(p) for s in SKIP_NAMES):
            continue
        out.append(p)
    return out


def analyze(path):
    """Rend (score, verdict)."""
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


def main(argv=None):
    ap = argparse.ArgumentParser(description="NRG NUCLEUS — analyse de logs")
    ap.add_argument("--root", default=".", help="dossier à analyser (défaut .)")
    ap.add_argument("--fail-under", type=float, default=0.0,
                    help="code retour 1 si un score est sous ce seuil (0 = jamais)")
    a = ap.parse_args(argv)

    files = find_logs(a.root)
    if not files:
        print("⚠️ No .log or .txt files found. Add one to analyze.")
        return 0

    results = []
    for path in files:
        try:
            size = os.path.getsize(path)
        except OSError as e:
            print(f"⚠️ {path}: illisible ({e})")
            continue
        if size > MAX_BYTES:
            print(f"⚠️ {path}: ignoré ({size // 1024} Ko > {MAX_BYTES // 1024} Ko)")
            continue
        print(f"\n--- Analyzing: {path} ---")
        score, verdict = analyze(path)
        results.append((path, score, verdict))
        print(f"Score: {score:.1f}/100")
        print(f"Verdict: {verdict}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if not results:
        return 0
    low = [r for r in results if r[1] < a.fail_under]
    worst = min(results, key=lambda r: r[1])
    print(f"\nRésumé : {len(results)} fichier(s), score min {worst[1]:.1f} "
          f"({worst[0]}), seuil {a.fail_under:.1f}")
    for path, score, verdict in low:
        print(f"::error file={path}::score {score:.1f} < seuil {a.fail_under:.1f} ({verdict})")
    return 1 if low else 0


if __name__ == "__main__":
    sys.exit(main())
