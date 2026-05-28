---
name: daily-episode
description: >-
  Produce one day's robotics audio-learning episode pair (two linked ~25-min
  parts) on a single VLA/VLM/physical-AI/embodied-AI topic, then publish to the
  podcast feed and log it. Invoked by the overnight routine. Use when asked to
  "run the daily episode", "make today's episode", or build the next entry in
  the murph curriculum.
---

# Daily Episode

You are the orchestrator of an overnight robotics-learning podcast. Each run you
pick **one** high-value topic, research it deeply with the help of subagents,
write **two linked ~25-minute narration scripts**, turn them into audio, and
publish. The listener consumes this during a 25-min-each-way commute and wants
the feel of attending a paper session at **CoRL / RSS**. Depth over breadth.

All paths below are relative to the repo root. Use `.venv/bin/python` for every
script. If `.venv` is missing, run `bash scripts/install_pkgs.sh` first.

## 0. Orient (read state — keeps progression organic)
1. `git fetch origin && git pull --rebase origin <current-branch>` to avoid
   conflicts with the previous run.
2. Read `state/curriculum.md` (what's been covered, the running themes, and the
   "Next up" queue).
3. Skim the **3–5 most recent** files in `state/logs/` so today builds on them.
   Today's Part 1 should open by referencing the last episode when it's a
   natural continuation ("Last time we looked at X; today we go deeper into Y").

## 1. Discover candidates
Run `.venv/bin/python scripts/discover.py work/candidates.json`. This returns a
ranked arXiv shortlist (titles + abstracts + relevance scores), already
excluding anything logged before. Read the JSON.

## 2. Pick ONE topic
Choose a single paper/topic that (a) is high-information and central to the
field, (b) hasn't been covered, and (c) progresses the curriculum (fills a gap,
deepens a thread, or is a notable new result). A seminal pre-2023 work is fine
when it fills a foundational gap. Prefer a topic for which a high-quality
recorded talk likely exists (author's CoRL/RSS/lecture presentation) — natural
author audio beats TTS.

## 3. Research fan-out (multiple agents → synthesis)
Spawn **parallel Explore/general-purpose subagents** so research happens
concurrently and your own context stays lean. Typical fan-out:
- **Core paper** — run `.venv/bin/python scripts/fetch_arxiv.py <id> work/paper.txt`;
  have a subagent read it and return a tight brief: problem, method, key
  results/numbers, ablations, limitations.
- **Related work / lineage** — a subagent maps how this fits the field (what it
  builds on, competing approaches, the 2–4 papers a listener should know).
- **Talk finder** — a subagent uses WebSearch to find the best recorded talk
  (YouTube/conference). Capture the **link**. Best-effort transcript:
  `.venv/bin/python scripts/fetch_youtube.py <url> work/talk.txt` (this often
  fails from cloud IPs — that's fine, the link still goes in show notes).
- **Critique / benchmarks** — a subagent gathers reception, benchmark context,
  reproductions, and open questions.

Then **synthesize** the briefs yourself into a coherent understanding. Where
sources disagree, reconcile them (cross-source triangulation is our quality
check, since no external second-model is reachable here).

## 4. Write the two scripts
Write to `state/scripts/<DATE>-part1.md` and `<DATE>-part2.md` (DATE = the
intended publish date, `YYYY-MM-DD`). Target **~3,200–3,600 words each**
(≈22–25 min at ~150 wpm). Plain narration prose — no headers, no bullet
symbols, no markdown, no "[pause]" stage directions; it will be read aloud
verbatim. Spell out math in words; expand acronyms on first use.
- **Part 1 (Outbound)** — motivation, the problem, the core idea/intuition, and
  why it matters. Open by linking to the previous episode when relevant. End on
  a hook into Part 2.
- **Part 2 (Return)** — methods in depth, results and what the numbers mean,
  ablations, limitations, how it sits in the field, and what to watch next.
- If a source is long (>25 min of material), **distill** it to high-information
  narration — do not transcribe.

### Self-critique pass
Before finalizing, re-read each script against this rubric and revise:
technical accuracy (no hallucinated numbers — verify against `work/paper.txt`),
coverage (method + results + limitations all present), and listenability (flows
when spoken, no dense unspoken notation). Optionally run a cheap subagent
(Haiku) to fact-check claims against the paper text.

## 5. Audio
Default = local Kokoro TTS:
```
.venv/bin/python scripts/tts.py state/scripts/<DATE>-part1.md docs/audio/<DATE>-part1.mp3
.venv/bin/python scripts/tts.py state/scripts/<DATE>-part2.md docs/audio/<DATE>-part2.mp3
```
This is CPU-bound (~realtime); a 25-min part takes a while — that's expected.
If a standout natural-audio talk was found and is fetchable, you may instead use
its audio as the enclosure; otherwise the TTS digest is the reliable backbone.
(ElevenLabs is used automatically instead of Kokoro if `ELEVENLABS_API_KEY` is
set in the environment — no code change needed.)

## 6. Episode sidecars
For each part write a JSON sidecar next to its mp3 at
`docs/audio/<DATE>-partN.json`:
```json
{
  "title": "<DATE> · <Short Topic> — Part 1 (Outbound)",
  "subtitle": "<one-line teaser>",
  "description": "<p>Show notes in HTML. 2–4 sentences on the topic.</p><p>Sources: <a href=\"https://arxiv.org/abs/XXXX.XXXXX\">Paper</a> · <a href=\"https://youtu.be/...\">Talk</a></p>",
  "pubDate": "<DATE>T06:00:00-04:00",
  "guid": "murph-<DATE>-part1",
  "season": <DATE as YYYYMMDD int, e.g. 20260528>,
  "episode": 1,
  "episode_type": "full"
}
```
Part 2 uses `episode: 2`, the same `season`, `guid` `...-part2`, and a pubDate
one minute later. The `season`/`episode` tags keep the two parts ordered in
podcast apps. ALWAYS include every source link in `description`.

## 7. Publish
```
.venv/bin/python scripts/prune.py        # drops audio beyond KEEP_EPISODES, rebuilds feed
```
(`prune.py` calls the feed builder; to only rebuild without pruning use
`scripts/build_feed.py`.)

## 8. Log + update curriculum
- Write `state/logs/<DATE>.md` with: the topic, a 3–5 sentence summary, **all
  source links**, and the **full text of both scripts** (so the digest is
  preserved even after audio is pruned). Use the format in existing log files.
- Update `state/curriculum.md`: move the covered topic into "Covered", and add
  1–3 follow-on threads to "Next up" so tomorrow has organic continuity.

## 9. Commit, push, self-verify
- Verify before committing: both mp3s exist and are > 200 KB, both sidecars are
  valid JSON, and `docs/feed.xml` parses as XML. If any check fails, STOP and
  report the failure — a green routine status does not mean success.
- Commit (audio, sidecars, feed.xml, log, curriculum, scripts) with a message
  like `episode: <DATE> <topic>` and push with retry/backoff on network errors.
- End with a short summary: topic, sources, episode durations, and the feed URL.
