# Whole-Corpus Agent Self-Audit

Give an AI agent's **entire** operating corpus — memory notes, skill files,
scheduled jobs, standing rules — to [SubQ Savant](https://subq.ai) in **one
context**, and ask it to audit the agent against itself.

Long-lived agents accumulate instructions across dozens of files over months.
New owner orders land in one document while the old rule they replaced keeps
living in three others, silently winning. Short-context models + retrieval
cannot see this: the contradiction only exists **between** documents, and no
single retrieved chunk contains both sides. A million-token reasoning model
reading the whole corpus at once can.

## What it finds

1. **Stale rules defeating newer orders** — an old instruction overriding a
   newer decision elsewhere in the corpus.
2. **Cross-document contradictions** — two files prescribing opposite behavior.
3. **Dead scheduled load** — recurring jobs watching services that no longer
   exist, or duplicating each other.
4. **Duplicated / bloated instructions** — the same policy restated in many
   places, or a file far larger than its live content.

Each finding comes back with severity, the files involved, a quote from each
side, and the concrete fix.

## How Savant is used

One call to the SubQ Responses API (`subq-savant-1.4`): the full corpus is
concatenated file-by-file into a single prompt that names the four failure
classes above and demands file-level evidence for every finding. No chunking,
no embeddings, no retrieval — the whole point is that Savant holds the entire
corpus in context and reasons across it.

## Run it

```bash
export SUBQ_API_KEY=...        # from console.subq.ai, never committed
python3 audit.py examples/demo-corpus
python3 audit.py path/to/your/agent-corpus --out report.md
python3 audit.py examples/demo-corpus --dry-run   # print the prompt only
```

No dependencies beyond the Python 3 standard library. The key is read from
the environment and never written to disk or logs.

## Demo

`examples/demo-corpus/` is a small **synthetic** agent corpus with planted
cross-document contradictions (a retired model still routed as primary, an
auto top-up rule vs a free-only order, hourly posts the owner cancelled,
two watches on a dead service, a reply-language conflict, duplicated policy
text). One real Savant call on it returned **6 findings — 2 high, 3 medium,
1 low** — including correctly ranking the paid-fallback violation as the most
important fix. Full output: [`output/demo-output.md`](output/demo-output.md).

![Demo audit result](output/demo-screenshot.png)

## Measured in real use (sanitized)

This tool is the public version of a workflow already run on a real,
long-lived personal agent corpus in December 2026:

- **6 parallel audit tracks** (memory corpus, judge/gate rules, schedules,
  skills, security, project state), each one whole-corpus Savant call.
- Findings were executed the same day: dead recurring jobs switched off
  (hundreds of scheduled runs/day removed), one bloated skill file cut from
  **55,448 → 5,578 bytes** with stale history archived, file permissions
  tightened across the workspace.
- The most valuable finding class was stale mechanisms silently defeating
  newer owner orders — exactly what this tool is built to surface.

Private corpus content is not included anywhere in this repo; the demo corpus
is fully synthetic.

## License

MIT
