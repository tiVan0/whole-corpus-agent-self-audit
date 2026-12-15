#!/usr/bin/env python3
"""Whole-Corpus Agent Self-Audit.

Reads an agent's entire corpus (memory, skills, schedules, rules) and sends it
to SubQ Savant in ONE context, asking for cross-document contradictions:
stale rules defeating newer orders, dead scheduled load, and duplicated or
conflicting instructions. These findings are invisible to short-context
models + retrieval, because the contradiction only exists between documents.

Usage:
  SUBQ_API_KEY=... python3 audit.py examples/demo-corpus
  python3 audit.py examples/demo-corpus --dry-run   # print the prompt only

The API key is read from the SUBQ_API_KEY environment variable and is never
written to disk or logs by this tool.
"""
import argparse, json, os, sys, urllib.request
from pathlib import Path

API_URL = "https://api.subq.ai/v1/responses"
MODEL = "subq-savant-1.4"
TEXT_SUFFIXES = {".md", ".txt", ".yaml", ".yml", ".json", ".toml"}

PROMPT_TEMPLATE = """You are auditing an AI agent's operating corpus: its memory notes,
skill files, scheduled jobs, and standing rules. The ENTIRE corpus follows,
file by file. Because you can see all of it at once, look specifically for
problems that only exist BETWEEN documents:

1. STALE RULES defeating newer orders (an old instruction silently overrides
   a newer decision elsewhere in the corpus).
2. CONTRADICTIONS between documents (two files prescribing opposite behavior).
3. DEAD SCHEDULED LOAD (recurring jobs watching things that no longer exist
   or duplicating each other).
4. DUPLICATED / BLOATED instructions (the same rule restated in many places,
   or a file far larger than its live content).

For each finding give: severity (high/medium/low), the files involved, a
one-line quote or paraphrase from each side, and the concrete fix.
End with a short summary: total findings by severity and the single most
important fix. Be specific; do not invent files or quotes.

===== CORPUS START =====
{corpus}
===== CORPUS END ====="""

def load_corpus(root: Path) -> str:
    parts = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in TEXT_SUFFIXES):
        rel = path.relative_to(root)
        parts.append(f"\n--- FILE: {rel} ({path.stat().st_size} bytes) ---\n")
        parts.append(path.read_text(encoding="utf-8", errors="replace"))
    if not parts:
        sys.exit(f"No text files found under {root}")
    return "".join(parts)

def call_savant(prompt: str) -> dict:
    key = os.environ.get("SUBQ_API_KEY")
    if not key:
        sys.exit("Set SUBQ_API_KEY first (get a key at console.subq.ai).")
    body = json.dumps({"model": MODEL, "input": prompt}).encode()
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.load(resp)

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("corpus", type=Path, help="folder containing the agent corpus")
    ap.add_argument("--dry-run", action="store_true", help="print prompt, do not call the API")
    ap.add_argument("--out", type=Path, help="also write the report to this file")
    args = ap.parse_args()

    corpus = load_corpus(args.corpus)
    prompt = PROMPT_TEMPLATE.format(corpus=corpus)
    print(f"Corpus: {len(corpus):,} chars in one context.", file=sys.stderr)
    if args.dry_run:
        print(prompt)
        return
    result = call_savant(prompt)
    report = result.get("output_text") or json.dumps(result, indent=2)
    usage = result.get("usage", {})
    print(report)
    print(f"\n[usage: {usage}]", file=sys.stderr)
    if args.out:
        args.out.write_text(report + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
