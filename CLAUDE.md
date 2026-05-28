# murph — overnight robotics audio-learning podcast

This repo autonomously builds a daily podcast that turns the frontier of
**vision-language-action (VLA), vision-language models (VLM), physical AI,
embodied AI, and general robotics intelligence** into a deep-but-digestible
listening experience for a ~25-min-each-way commute — in the spirit of attending
a paper session at **CoRL / RSS**.

Each run produces **two linked ~25-minute episodes** on **one** topic (Part 1
outbound, Part 2 return), narrated to audio, published to a podcast RSS feed on
GitHub Pages, and logged. A scheduled "routine" runs it **Mon–Thu**.

## How a run works
The end-to-end protocol lives in the **`daily-episode` skill**
(`.claude/skills/daily-episode/SKILL.md`). To run it manually:

> Run the daily-episode skill.

Claude (the orchestrator) reads prior state, discovers + ranks arXiv candidates,
picks one topic, **fans out to parallel research subagents** (core paper,
related work, talk transcript, critiques), synthesizes their briefs into the two
scripts, self-critiques, generates audio, updates the feed, logs the digest, and
commits + pushes.

Principles: **depth over breadth** (one topic per day), **organic progression**
(each episode references prior ones via `state/curriculum.md` + `state/logs/`),
**arXiv is the dependable backbone** and talks are best-effort, **natural author
audio beats TTS** (so source links always go in show notes and a fetchable talk
can serve as the enclosure), and **no hallucinated numbers** (verify against the
fetched paper text).

## Layout
- `scripts/` — deterministic helpers (run with `.venv/bin/python`):
  `discover.py` (arXiv shortlist), `fetch_arxiv.py` (full text), `fetch_youtube.py`
  (best-effort transcript), `tts.py` (audio), `build_feed.py` / `prune.py` (feed),
  `make_cover.py` (one-time cover art), `config.py` (all settings via env vars).
- `state/curriculum.md` — covered topics + "Next up" queue (read first each run).
- `state/logs/YYYY-MM-DD.md` — dated digest: topic, **all source links**, and the
  full text of both scripts (preserved forever, even after audio is pruned).
- `state/scripts/` — the raw narration scripts.
- `docs/` — served by GitHub Pages: `feed.xml`, `index.html`, `cover.jpg`,
  `audio/YYYY-MM-DD-partN.mp3` + `.json` sidecars.
- `models/` — Kokoro TTS files (gitignored; fetched by setup).

## Audio / TTS
Default engine is **Kokoro** (local, free, Apache-2.0), parallelized across CPU
cores — see `scripts/tts.py`. To upgrade to **ElevenLabs**, set
`ELEVENLABS_API_KEY` in the environment; no code change needed. Tune via env
vars in `config.py` (`MURPH_TTS_ENGINE`, `MURPH_KOKORO_VOICE`, `MURPH_TTS_JOBS`,
`MURPH_MP3_BITRATE`, `MURPH_KEEP_EPISODES`, `MURPH_SITE_BASE`, …).

## One-time setup (do this in the Claude Code on the web UI)
1. **Make this repo public** and enable **GitHub Pages** → Settings ▸ Pages ▸
   Source = `Deploy from a branch`, branch = `main`, folder = `/docs`.
   The feed will be at `https://sdbhosale.github.io/murph/feed.xml`.
2. **Routine** (claude.ai/code/routines ▸ New routine):
   - Repo = `sdbhosale/murph`; **model = Opus**.
   - Prompt = `Run the daily-episode skill end to end.`
   - Schedule (cron) = `0 21 * * 0-3` (Sun–Wed evening → ready for Mon–Thu
     mornings; pick your own local time).
   - Enable **"Allow unrestricted branch pushes"** (so it can commit to `main`).
3. **Environment** ▸ network = **Custom**, allowlist:
   `arxiv.org`, `export.arxiv.org`, `*.arxiv.org`, `*.youtube.com`,
   `*.googlevideo.com`, `*.github.io`, `release-assets.githubusercontent.com`,
   `huggingface.co`, `api.elevenlabs.io`; **check "include default package
   managers"**. Set the **setup script** to `bash scripts/install_pkgs.sh`.
   (Optionally add `ELEVENLABS_API_KEY` and `MURPH_OWNER_EMAIL`.)
4. **Subscribe** once in Apple Podcasts ▸ Library ▸ ••• ▸ *Add a Show by URL* →
   your `feed.xml`, and enable automatic downloads over WiFi.

The setup script installs Python deps and the Kokoro model (cached by the
environment). A `SessionStart` hook also runs it, fast-pathing out when already
installed.
