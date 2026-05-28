"""Best-effort YouTube transcript fetch.

Cloud datacenter IPs are frequently blocked by YouTube, so this is a BONUS
source, never load-bearing. On any failure it exits non-zero with a reason on
stderr and writes nothing; the orchestrator should fall back to arXiv-only.

CLI:  python fetch_youtube.py <url-or-id> [outfile]
"""
import re
import sys
from pathlib import Path


def video_id(s):
    s = s.strip()
    for pat in (
        r"(?:v=|/shorts/|youtu\.be/|/embed/)([A-Za-z0-9_-]{11})",
        r"^([A-Za-z0-9_-]{11})$",
    ):
        m = re.search(pat, s)
        if m:
            return m.group(1)
    return s


def get_transcript(vid):
    from youtube_transcript_api import YouTubeTranscriptApi

    langs = ["en", "en-US", "en-GB"]
    # Newer (1.x) instance API
    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(vid, languages=langs)
        return " ".join(snip.text for snip in fetched)
    except AttributeError:
        pass
    # Older (0.6.x) static API
    data = YouTubeTranscriptApi.get_transcript(vid, languages=langs)
    return " ".join(d["text"] for d in data)


def main():
    if len(sys.argv) < 2:
        print("usage: python fetch_youtube.py <url-or-id> [outfile]", file=sys.stderr)
        sys.exit(2)
    vid = video_id(sys.argv[1])
    try:
        text = re.sub(r"\s+", " ", get_transcript(vid)).strip()
    except Exception as e:  # noqa: BLE001 - best-effort, any failure is non-fatal
        print(f"youtube transcript unavailable for {vid}: {type(e).__name__}: {e}",
              file=sys.stderr)
        sys.exit(1)
    if not text:
        print(f"empty transcript for {vid}", file=sys.stderr)
        sys.exit(1)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text, encoding="utf-8")
        print(f"wrote {sys.argv[2]} ({len(text.split())} words)", file=sys.stderr)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
