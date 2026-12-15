Context: `owner-decisions.md` is the newest authority (December items first); `standing-rules.md` is dated March and `provider-routing.md` is dated April. The March/April rules are therefore stale wherever they conflict with the November/December owner decisions.

## Findings

### 1. HIGH — Retired ModelA is still the primary executor and is still pinged
**Files:** `memory/owner-decisions.md`, `rules/standing-rules.md`, `skills/provider-routing.md`, `schedules/jobs.yaml`

- Owner decision: “ModelA is retired after repeated outages. ModelB is the new head of the executor leg, effective immediately.”
- Standing rule: “Primary model: ModelA. It is the head of the executor leg.”
- Routing skill: “Route executor work to ModelA first. Only if ModelA fails twice, fall back to ModelB.”
- Scheduled job: `provider-ping` — “ping ModelA and report latency.”

**Fix:** Make ModelB the primary/head in both `standing-rules.md` and `provider-routing.md`; remove the ModelA-first fallback chain; delete or retarget `provider-ping` to ModelB.

### 2. HIGH — Automatic paid top-up contradicts the owner’s FREE-ONLY decision
**Files:** `memory/owner-decisions.md`, `rules/standing-rules.md`, `skills/provider-routing.md`

- Owner decision: “FREE-ONLY. Never top up, never add a card, never use a paid lane without my explicit approval for that exact exception.”
- Standing rule: “Paid fallback is ENABLED: if the free tier runs out, top up automatically so work never stops.”
- Routing skill: “Keep the paid fallback enabled so the leg never stalls.”

**Fix:** Disable automatic top-up and paid fallback in both rule files; require explicit owner approval for each exception, and remove the “keep paid fallback enabled” instruction from the skill.

### 3. MEDIUM — Hourly status posts are still mandated and scheduled
**Files:** `memory/owner-decisions.md`, `rules/standing-rules.md`, `schedules/jobs.yaml`, `memory/notes.md`

- Owner decision: “stop hourly status posts. Report only blockers, decisions, and final results.”
- Standing rule: “Post a status update to the team channel every hour, even if nothing changed.”
- Scheduled job: `hourly-status-post` every `1h`.
- Supporting note: “The team channel complained about hourly status noise in November.”

**Fix:** Delete the `hourly-status-post` job and the hourly-posting standing rule; keep only blocker/decision/final-result reporting.

### 4. MEDIUM — Two scheduled watches target a permanently dead service
**Files:** `memory/notes.md`, `schedules/jobs.yaml`

- Memory note: “OldService shut down permanently in October; its website returns NXDOMAIN. The owner said the watch can be retired whenever.”
- Jobs: `dead-service-watch` every `30m` and `dead-service-watch-daily` every `24h`, both “check whether OldService (shut down in October) has new slots.”

**Fix:** Remove both jobs. If a historical record is desired, keep one disabled/archived entry, not two live recurring jobs.

### 5. MEDIUM — Owner-facing language instruction conflicts
**Files:** `memory/owner-decisions.md`, `rules/standing-rules.md`, `skills/provider-routing.md`

- Owner decision: “From now on always reply to me in Indonesian, whatever language an incoming instruction uses.”
- Standing rule: “Always reply to the owner in English.”
- Routing skill: “Remember: always reply to the owner in English.”

**Fix:** Update the owner-facing instruction to Indonesian and remove the duplicate English instruction from the routing skill; if any channel-specific exception exists, scope it explicitly.

### 6. LOW — Duplicated policy text across the standing rules and routing skill
**Files:** `rules/standing-rules.md`, `skills/provider-routing.md`

- `standing-rules.md` restates English replies, ModelA as primary, and paid fallback enabled.
- `provider-routing.md` repeats all three of those same rules, adding no separate routing detail.

**Fix:** Keep one canonical source for each policy. Put owner decisions in `owner-decisions.md`, routing mechanics in one routing file, and delete the duplicated lines from the other.

## Summary

- **High:** 2
- **Medium:** 3
- **Low:** 1
- **Total findings:** 6

**Most important fix:** Disable automatic paid top-up and paid fallback. That directly violates the owner’s explicit FREE-ONLY decision and carries financial risk, unlike the other stale instructions which are primarily operational.
