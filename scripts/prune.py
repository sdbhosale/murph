"""Delete audio + sidecars beyond the newest KEEP_EPISODES, then rebuild the feed.

Keeps the repo (and the GitHub Pages 1 GB budget) bounded. The full text digest
of every episode is preserved forever in state/logs/, only the audio is pruned.

CLI:  python prune.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config
import build_feed


def prune():
    metas = list(config.AUDIO.glob("*.json"))
    metas.sort(key=lambda p: build_feed._parse_dt(_pubdate(p)), reverse=True)
    removed = []
    for old in metas[config.KEEP_EPISODES :]:
        mp3 = old.with_suffix(".mp3")
        if mp3.exists():
            mp3.unlink()
        old.unlink(missing_ok=True)
        removed.append(mp3.name)
    return removed


def _pubdate(meta_path):
    try:
        return json.loads(meta_path.read_text(encoding="utf-8")).get("pubDate")
    except (OSError, json.JSONDecodeError):
        return None


def main():
    removed = prune()
    for name in removed:
        print(f"pruned {name}")
    n = build_feed.build()
    print(f"kept {n} items; feed rebuilt")


if __name__ == "__main__":
    main()
