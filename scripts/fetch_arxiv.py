"""Fetch an arXiv paper's metadata + full text.

Prefers the LaTeXML HTML render (clean, token-efficient); falls back to ar5iv,
then to PDF text extraction.

CLI:  python fetch_arxiv.py <id-or-url> [outfile]
      -> writes "TITLE / AUTHORS / ABSTRACT / <full text>" to outfile (or stdout)
      -> prints a one-line JSON summary to stderr
"""
import json
import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: F401  (kept for path/consistency)

UA = {"User-Agent": "murph-audio-learning/1.0 (research summarizer)"}


def normalize_id(s):
    s = s.strip()
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", s)
    if m:
        return m.group(1) + (m.group(2) or "")
    m = re.search(r"([a-z\-]+/\d{7})(v\d+)?", s)
    if m:
        return m.group(1) + (m.group(2) or "")
    return s


def get_metadata(arxiv_id):
    import arxiv

    base = re.sub(r"v\d+$", "", arxiv_id)
    client = arxiv.Client()
    res = next(client.results(arxiv.Search(id_list=[base])))
    return {
        "id": base,
        "title": res.title.strip(),
        "authors": [a.name for a in res.authors],
        "abstract": " ".join(res.summary.split()),
        "published": res.published.isoformat() if res.published else None,
        "url": res.entry_id,
        "pdf_url": res.pdf_url,
        "categories": res.categories,
    }


def _html_to_text(html):
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    for m in soup.find_all("math"):
        alt = m.get("alttext")
        m.replace_with(f" {alt} " if alt else " ")
    main = (
        soup.find("article")
        or soup.find("div", class_="ltx_page_content")
        or soup.body
        or soup
    )
    text = main.get_text("\n")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    out = re.sub(r"\n{3,}", "\n\n", "\n".join(lines))
    return out


def fetch_full_text(arxiv_id):
    urls = [
        f"https://arxiv.org/html/{arxiv_id}",
        f"https://ar5iv.org/abs/{arxiv_id}",
        f"https://ar5iv.labs.arxiv.org/html/{arxiv_id}",
    ]
    for url in urls:
        try:
            r = requests.get(url, headers=UA, timeout=40, allow_redirects=True)
        except requests.RequestException:
            continue
        if r.status_code == 200 and len(r.text) > 3000 and "<html" in r.text.lower():
            text = _html_to_text(r.text)
            if len(text) > 1500:
                return text, url
    # PDF fallback
    try:
        import fitz

        r = requests.get(
            f"https://arxiv.org/pdf/{arxiv_id}", headers=UA, timeout=90
        )
        r.raise_for_status()
        doc = fitz.open(stream=r.content, filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
        return text, f"https://arxiv.org/pdf/{arxiv_id}"
    except Exception:
        return None, None


def fetch(arxiv_id_or_url):
    arxiv_id = normalize_id(arxiv_id_or_url)
    meta = get_metadata(arxiv_id)
    text, source = fetch_full_text(arxiv_id)
    if not text:
        text = meta["abstract"]
        source = "abstract-only"
    header = (
        f"TITLE: {meta['title']}\n"
        f"AUTHORS: {', '.join(meta['authors'])}\n"
        f"ARXIV: {meta['url']}\n"
        f"PUBLISHED: {meta['published']}\n"
        f"ABSTRACT: {meta['abstract']}\n"
        f"FULLTEXT_SOURCE: {source}\n"
        f"{'=' * 70}\n"
    )
    return header + text, meta, source


def main():
    if len(sys.argv) < 2:
        print("usage: python fetch_arxiv.py <id-or-url> [outfile]", file=sys.stderr)
        sys.exit(2)
    body, meta, source = fetch(sys.argv[1])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(body, encoding="utf-8")
        dest = sys.argv[2]
    else:
        sys.stdout.write(body)
        dest = "<stdout>"
    print(
        json.dumps(
            {
                "id": meta["id"],
                "title": meta["title"],
                "words": len(body.split()),
                "source": source,
                "out": dest,
            }
        ),
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
