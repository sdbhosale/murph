"""Build the podcast RSS feed (docs/feed.xml) from per-episode sidecars.

Each episode is a pair of files in docs/audio/:
  <name>.mp3   - the audio enclosure
  <name>.json  - {title, subtitle, description, pubDate, guid}
    pubDate: ISO 8601 with timezone offset (e.g. 2026-05-28T21:00:00-04:00)

CLI:  python build_feed.py
"""
import datetime
import json
import sys
from pathlib import Path

from feedgen.feed import FeedGenerator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config


def _duration_str(nbytes):
    secs = int(nbytes * 8 / (config.MP3_BITRATE_KBPS * 1000))
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def _parse_dt(value):
    try:
        dt = datetime.datetime.fromisoformat(value)
    except (TypeError, ValueError):
        dt = datetime.datetime.now(datetime.timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return dt


def collect():
    episodes = []
    for meta_path in config.AUDIO.glob("*.json"):
        mp3 = meta_path.with_suffix(".mp3")
        if not mp3.exists():
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        meta["_file"] = mp3.name
        meta["_bytes"] = mp3.stat().st_size
        meta["_dt"] = _parse_dt(meta.get("pubDate"))
        episodes.append(meta)
    episodes.sort(key=lambda e: e["_dt"], reverse=True)
    return episodes


def build():
    episodes = collect()
    fg = FeedGenerator()
    fg.load_extension("podcast")
    fg.id(config.SITE_BASE)
    fg.title(config.PODCAST_TITLE)
    fg.link(
        [
            {"href": config.FEED_URL, "rel": "self"},
            {"href": config.SITE_BASE, "rel": "alternate"},
        ]
    )
    fg.description(config.PODCAST_DESC)
    fg.language(config.PODCAST_LANGUAGE)
    fg.author({"name": config.PODCAST_AUTHOR, "email": config.PODCAST_OWNER_EMAIL})
    fg.logo(config.COVER_URL)
    fg.image(url=config.COVER_URL, title=config.PODCAST_TITLE, link=config.SITE_BASE)
    fg.podcast.itunes_author(config.PODCAST_AUTHOR)
    fg.podcast.itunes_summary(config.PODCAST_DESC)
    fg.podcast.itunes_category(config.PODCAST_CATEGORY)
    fg.podcast.itunes_image(config.COVER_URL)
    fg.podcast.itunes_explicit("no")
    fg.podcast.itunes_owner(name=config.PODCAST_AUTHOR, email=config.PODCAST_OWNER_EMAIL)

    for e in episodes:
        fe = fg.add_entry()
        guid = e.get("guid") or e["_file"]
        fe.id(guid)
        fe.guid(guid, permalink=False)
        fe.title(e.get("title", e["_file"]))
        fe.description(e.get("description", e.get("title", "")))
        if e.get("subtitle"):
            fe.podcast.itunes_subtitle(e["subtitle"][:255])
        fe.enclosure(f"{config.AUDIO_BASE}/{e['_file']}", str(e["_bytes"]), "audio/mpeg")
        fe.podcast.itunes_duration(_duration_str(e["_bytes"]))
        if e.get("episode") is not None:
            fe.podcast.itunes_episode(int(e["episode"]))
        if e.get("season") is not None:
            fe.podcast.itunes_season(int(e["season"]))
        fe.podcast.itunes_episode_type(e.get("episode_type", "full"))
        fe.published(e["_dt"])

    config.DOCS.mkdir(parents=True, exist_ok=True)
    fg.rss_file(str(config.DOCS / "feed.xml"), pretty=True)
    return len(episodes)


def main():
    n = build()
    print(f"wrote {config.DOCS / 'feed.xml'} ({n} items)")


if __name__ == "__main__":
    main()
