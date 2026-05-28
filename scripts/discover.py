"""Discover and rank recent arXiv candidates in the embodied-AI / robotics space.

Emits a small JSON shortlist (title + abstract + score) so the orchestrator can
pick ONE topic cheaply, without ingesting full texts. Talks/podcasts are found
by the orchestrator via web search at runtime (YouTube is unreliable from cloud
IPs), so this script is arXiv-only by design.

CLI:  python discover.py [outfile.json]
"""
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config


def load_seen_ids():
    """arXiv ids already covered, parsed from dated logs."""
    seen = set()
    for f in config.LOGS.glob("*.md"):
        try:
            txt = f.read_text(encoding="utf-8")
        except OSError:
            continue
        seen |= set(re.findall(r"arxiv\.org/(?:abs|html|pdf)/(\d{4}\.\d{4,5})", txt))
        seen |= set(re.findall(r"arXiv:(\d{4}\.\d{4,5})", txt))
    return seen


def score(title, abstract):
    text = f"{title}\n{abstract}".lower()
    hits, matched = 0, []
    for kw in config.RELEVANCE_KEYWORDS:
        if kw in text:
            # multi-word, high-precision terms weigh more
            w = 3 if " " in kw or len(kw) > 8 else 1
            hits += w
            matched.append(kw)
    return hits, matched


def search(max_results=200):
    import arxiv

    cats = " OR ".join(f"cat:{c}" for c in config.ARXIV_CATEGORIES)
    topic = (
        'abs:"vision-language-action" OR abs:VLA OR abs:embodied OR abs:robot '
        'OR abs:manipulation OR abs:humanoid OR abs:"robot learning" '
        'OR abs:teleoperation OR abs:"diffusion policy" OR abs:dexterous'
    )
    query = f"({cats}) AND ({topic})"
    client = arxiv.Client(page_size=100, delay_seconds=3, num_retries=3)
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )
    return list(client.results(search))


def discover():
    seen = load_seen_ids()
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(
        days=config.DISCOVER_LOOKBACK_DAYS
    )
    out = []
    for r in search():
        base_id = r.get_short_id().split("v")[0]
        if base_id in seen:
            continue
        if r.published and r.published < cutoff:
            continue
        sc, matched = score(r.title, r.summary)
        if sc <= 0:
            continue
        out.append(
            {
                "id": base_id,
                "title": r.title.strip(),
                "authors": [a.name for a in r.authors][:6],
                "published": r.published.isoformat() if r.published else None,
                "categories": r.categories,
                "score": sc,
                "matched": matched,
                "url": f"https://arxiv.org/abs/{base_id}",
                "abstract": " ".join(r.summary.split()),
            }
        )
    out.sort(key=lambda c: (c["score"], c["published"] or ""), reverse=True)
    return out[: config.DISCOVER_MAX_CANDIDATES]


def main():
    candidates = discover()
    payload = {
        "generated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "lookback_days": config.DISCOVER_LOOKBACK_DAYS,
        "count": len(candidates),
        "candidates": candidates,
    }
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text, encoding="utf-8")
        print(f"wrote {sys.argv[1]} ({len(candidates)} candidates)", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
