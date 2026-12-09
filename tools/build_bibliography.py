"""Build and cross-verify docs/source/bibliography.bib from upstream HTML and MyST sources."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import posixpath
import re
import sys
from typing import Any

from bs4 import BeautifulSoup

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.upstream_config import DOCS_SOURCE_DIR, SKIP_SOURCE_DOCS, UPSTREAM_DIR

CITE_RE = re.compile(r"\{cite(?:[:a-zA-Z]*)?\}`([^`]+)`")
BIB_DIRECTIVE_RE = re.compile(
    r"(?P<fence>[`:]{3,})\{bibliography\}(?P<target>[^\n]*)\n(?P<body>.*?)^[ \t]*(?P=fence)[ \t]*$",
    re.M | re.S,
)
TOCTREE_OPEN_RE = re.compile(r"^([ \t]*)([`:]{3,})\{toctree\}(.*)$")


def normalize_docref(ref: str) -> str:
    """Normalize a docref path (strip .md/.txt, collapse // and backslashes)."""
    cleaned = ref.strip().replace("\\", "/")
    for suffix in (".md", ".txt"):
        if cleaned.endswith(suffix):
            cleaned = cleaned[: -len(suffix)]
    return posixpath.normpath(cleaned)


def _extract_toctree_targets(lines: list[str]) -> list[str]:
    """Extract ordered doc targets from MyST `{toctree}` and RST `.. toctree::` blocks."""
    targets: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        m = TOCTREE_OPEN_RE.match(line)
        if m:
            fence = m.group(2)
            fence_char = fence[0]
            fence_len = len(fence)
            i += 1
            while i < len(lines):
                ls = lines[i].strip()
                if ls and all(ch == fence_char for ch in ls) and len(ls) >= fence_len:
                    break
                if ls and not ls.startswith(":"):
                    tm = re.match(r"^.+?<([^>]+)>$", ls)
                    target = tm.group(1).strip() if tm else ls
                    if not re.match(r"^https?://", target):
                        targets.append(target)
                i += 1
        elif stripped.startswith(".. toctree::"):
            base_indent = len(line) - len(line.lstrip())
            i += 1
            while i < len(lines):
                raw = lines[i]
                ls = raw.strip()
                if ls and (len(raw) - len(raw.lstrip())) <= base_indent:
                    i -= 1
                    break
                if ls and not ls.startswith(":"):
                    tm = re.match(r"^.+?<([^>]+)>$", ls)
                    target = tm.group(1).strip() if tm else ls
                    if not re.match(r"^https?://", target):
                        targets.append(target)
                i += 1
        i += 1
    return targets


def walk_toctree(source_dir: Path = DOCS_SOURCE_DIR, start: str = "index") -> list[str]:
    """Walk toctree starting from `index.md` in depth-first Sphinx document order."""
    ordered: list[str] = []
    seen: set[str] = set()

    def walk(docref: str) -> None:
        norm = normalize_docref(docref)
        if norm in seen or f"{norm}.md" in SKIP_SOURCE_DOCS:
            return
        md_path = source_dir / f"{norm}.md"
        if not md_path.is_file():
            return
        seen.add(norm)
        ordered.append(norm)
        lines = md_path.read_text(encoding="utf-8").splitlines()
        parent = posixpath.dirname(norm)
        for target in _extract_toctree_targets(lines):
            child = posixpath.join(parent, target) if parent and parent != "." else target
            walk(child)

    walk(start)
    return ordered


def parse_upstream_bibliography(
    bib_html_path: Path,
) -> tuple[dict[int, str], dict[str, tuple[int, str]]]:
    """Parse `upstream/bibliography.html` into `by_num` and `by_id` maps."""
    soup = BeautifulSoup(bib_html_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
    by_num: dict[int, str] = {}
    by_id: dict[str, tuple[int, str]] = {}

    for div in soup.select("div.citation[role='doc-biblioentry']"):
        eid = (div.get("id") or "").strip()
        raw_text = re.sub(r"\s+", " ", div.get_text(" ", strip=True))
        m = re.match(r"^\[\s*(\d+)\s*\]\s*(.*)$", raw_text)
        if not m:
            continue
        num = int(m.group(1))
        clean_text = m.group(2).strip()
        by_num[num] = clean_text
        if eid:
            by_id[eid] = (num, clean_text)

    if not by_num:
        raise RuntimeError(f"No bibliography entries parsed from {bib_html_path}")
    expected_nums = list(range(1, len(by_num) + 1))
    if sorted(by_num) != expected_nums:
        raise RuntimeError(
            f"Non-contiguous numbering in {bib_html_path}: "
            f"count={len(by_num)}, min={min(by_num)}, max={max(by_num)}"
        )
    return by_num, by_id


def collect_inline_citations(
    source_dir: Path,
    ordered_docs: list[str],
) -> tuple[list[str], dict[str, list[list[str]]], dict[str, set[str]]]:
    """Collect unique inline `{cite}` keys in first-citation order and per-doc groups."""
    ordered_keys: list[str] = []
    seen_lower: set[str] = set()
    per_doc_groups: dict[str, list[list[str]]] = {}
    case_variants: dict[str, set[str]] = {}

    for doc in ordered_docs:
        text = (source_dir / f"{doc}.md").read_text(encoding="utf-8")
        groups: list[list[str]] = []
        for raw_group in CITE_RE.findall(text):
            group_keys: list[str] = []
            group_seen_lower: set[str] = set()
            for key in re.split(r"[,\s]+", raw_group.strip()):
                if not key:
                    continue
                lower = key.lower()
                case_variants.setdefault(lower, set()).add(key)
                if lower not in seen_lower:
                    seen_lower.add(lower)
                    ordered_keys.append(key)
                if lower not in group_seen_lower:
                    group_seen_lower.add(lower)
                    group_keys.append(key)
            if group_keys:
                groups.append(group_keys)
        per_doc_groups[doc] = groups

    return ordered_keys, per_doc_groups, case_variants


def cross_verify_inline_citations(
    upstream_dir: Path,
    ordered_keys: list[str],
    per_doc_groups: dict[str, list[list[str]]],
    by_num: dict[int, str],
    by_id: dict[str, tuple[int, str]],
) -> int:
    """Cross-verify extracted cite keys against upstream bibliography and per-page HTML links."""
    if len(ordered_keys) != len(by_num):
        raise RuntimeError(
            f"Inline cite key count ({len(ordered_keys)}) != upstream bibliography count "
            f"({len(by_num)}); refusing to write a misaligned bibliography.bib"
        )

    key_to_num = {key.lower(): idx for idx, key in enumerate(ordered_keys, start=1)}
    verified_links = 0
    mismatches: list[str] = []

    for doc, groups in per_doc_groups.items():
        expected_counts: Counter[int] = Counter()
        for group in groups:
            for key in group:
                expected_counts[key_to_num[key.lower()]] += 1

        html_path = upstream_dir / f"{doc}.html"
        if not html_path.is_file():
            mismatches.append(f"{doc}: missing upstream HTML {html_path}")
            continue

        soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
        main = soup.select_one("article") or soup.select_one('div[role="main"]')
        if main is None:
            mismatches.append(f"{doc}: no main article container in {html_path}")
            continue

        actual_counts: Counter[int] = Counter()
        for anchor in main.select("a.reference.internal"):
            href = anchor.get("href", "")
            m = re.search(r"(?:index|bibliography)\.html#(id\d+)$", href)
            if m and m.group(1) in by_id:
                actual_counts[by_id[m.group(1)][0]] += 1
                verified_links += 1

        if expected_counts != actual_counts:
            missing = dict(expected_counts - actual_counts)
            extra = dict(actual_counts - expected_counts)
            mismatches.append(f"{doc}: missing={missing}, extra={extra}")

    if mismatches:
        joined = "\n  ".join(mismatches[:10])
        raise RuntimeError(
            f"Citation cross-verification failed in {len(mismatches)} doc(s):\n  {joined}"
        )

    return verified_links


def _key_surname(key: str) -> str:
    m = re.match(r"(?:\d+)?([A-Za-z]+)", key)
    return m.group(1).lower() if m else ""


def _text_matches_surname(key: str, text: str) -> bool:
    surname = _key_surname(key)
    if not surname:
        return False
    first_token = re.split(r"[\s,;(]", text.strip(), maxsplit=1)[0].lower()
    return first_token.startswith(surname[:4])


def scrape_chapter_bibliographies(
    source_dir: Path,
    upstream_dir: Path,
    case_variants: dict[str, set[str]],
) -> tuple[dict[str, str], list[str]]:
    """Scrape rendered `<li id="idXXX">` texts for chapter `{bibliography}` directives."""
    candidates: dict[str, list[str]] = {}
    ordered_chapter_keys: list[str] = []
    seen_chapter_lower: set[str] = set()
    anomalies: list[str] = []

    for md_path in sorted(source_dir.rglob("*.md")):
        rel_md = md_path.relative_to(source_dir).as_posix()
        if rel_md in SKIP_SOURCE_DOCS or rel_md in {"index.md", "bibliography.md"}:
            continue

        text = md_path.read_text(encoding="utf-8")
        blocks = list(BIB_DIRECTIVE_RE.finditer(text))
        if not blocks:
            continue

        html_path = upstream_dir / rel_md.replace(".md", ".html")
        items: list[str] = []
        if html_path.is_file():
            soup = BeautifulSoup(
                html_path.read_text(encoding="utf-8", errors="replace"), "html.parser"
            )
            main = soup.select_one("article") or soup.select_one('div[role="main"]')
            container = main if main is not None else soup
            for li in container.select("li[id]"):
                if not re.match(r"^id\d+$", li.get("id", "")):
                    continue
                if li.find_parent("aside") is not None or li.find_parent("nav") is not None:
                    continue
                if li.find_parent("div", class_=re.compile(r"sidebar|toc|tree")) is not None:
                    continue
                items.append(re.sub(r"\s+", " ", li.get_text(" ", strip=True)))

        cursor = 0
        for block in blocks:
            keys = [
                line.strip()
                for line in block.group("body").splitlines()
                if line.strip() and not line.strip().startswith(":")
            ]
            for key in keys:
                lower = key.lower()
                case_variants.setdefault(lower, set()).add(key)
                if lower not in seen_chapter_lower:
                    seen_chapter_lower.add(lower)
                    ordered_chapter_keys.append(key)
                if cursor < len(items):
                    candidates.setdefault(lower, []).append(items[cursor])
                    cursor += 1
                else:
                    anomalies.append(f"{rel_md}: no rendered HTML <li> item for key {key}")

        if cursor != len(items):
            anomalies.append(
                f"{rel_md}: {len(items) - cursor} extra HTML <li> item(s) not consumed"
            )

    scraped: dict[str, str] = {}
    for key in ordered_chapter_keys:
        lower = key.lower()
        options = candidates.get(lower, [])
        if not options:
            continue
        chosen = next((opt for opt in options if _text_matches_surname(key, opt)), options[0])
        scraped[lower] = re.sub(r"^\[\s*\d+\s*\]\s*", "", chosen).strip()

    return scraped, anomalies


def bib_escape(value: str) -> str:
    """Keep BibTeX title braces balanced for pybtex."""
    return value.replace("{", "(").replace("}", ")")


def build_bibliography(
    source_dir: Path = DOCS_SOURCE_DIR,
    upstream_dir: Path = UPSTREAM_DIR,
) -> dict[str, Any]:
    """Generate `docs/source/bibliography.bib` and cross-verify against upstream HTML."""
    bib_html_path = upstream_dir / "bibliography.html"
    if not bib_html_path.is_file():
        raise FileNotFoundError(f"Missing upstream bibliography HTML: {bib_html_path}")

    by_num, by_id = parse_upstream_bibliography(bib_html_path)
    ordered_docs = walk_toctree(source_dir, start="index")
    ordered_keys, per_doc_groups, case_variants = collect_inline_citations(
        source_dir, ordered_docs
    )
    verified_links = cross_verify_inline_citations(
        upstream_dir, ordered_keys, per_doc_groups, by_num, by_id
    )

    scraped_chapter, chapter_anomalies = scrape_chapter_bibliographies(
        source_dir, upstream_dir, case_variants
    )

    lines: list[str] = []
    written_lower: set[str] = set()
    cited_count = 0
    chapter_only_count = 0
    placeholder_keys: list[str] = []

    # 1. Inline cited keys in exact first-citation order.
    for num, key in enumerate(ordered_keys, start=1):
        lower = key.lower()
        if lower in written_lower:
            continue
        written_lower.add(lower)
        text = by_num[num]
        lines.append(f"@misc{{{key},\n  title = {{{{{bib_escape(text)}}}}},\n}}\n")
        cited_count += 1

    # 2. Chapter-only `{bibliography}` keys scraped from upstream chapter HTMLs.
    for md_path in sorted(source_dir.rglob("*.md")):
        rel_md = md_path.relative_to(source_dir).as_posix()
        if rel_md in SKIP_SOURCE_DOCS or rel_md in {"index.md", "bibliography.md"}:
            continue
        text = md_path.read_text(encoding="utf-8")
        for match in BIB_DIRECTIVE_RE.finditer(text):
            for raw_line in match.group("body").splitlines():
                key = raw_line.strip()
                if not key or key.startswith(":"):
                    continue
                lower = key.lower()
                if lower in written_lower:
                    continue
                written_lower.add(lower)
                if lower in scraped_chapter:
                    entry_text = scraped_chapter[lower]
                    chapter_only_count += 1
                else:
                    entry_text = key
                    placeholder_keys.append(f"{rel_md}:{key}")
                lines.append(
                    f"@misc{{{key},\n  title = {{{{{bib_escape(entry_text)}}}}},\n}}\n"
                )

    out_bib = source_dir / "bibliography.bib"
    out_bib.write_text("\n".join(lines), encoding="utf-8", newline="\n")

    multi_case = {
        lower: sorted(variants)
        for lower, variants in sorted(case_variants.items())
        if len(variants) > 1
    }

    return {
        "bib_path": out_bib.relative_to(source_dir.parent.parent).as_posix(),
        "total_entries": len(lines),
        "cited_entries": cited_count,
        "chapter_only_entries": chapter_only_count,
        "placeholder_entries": placeholder_keys,
        "verified_inline_links": verified_links,
        "toctree_docs_walked": len(ordered_docs),
        "case_variants": multi_case,
        "chapter_anomalies": chapter_anomalies,
    }


def main() -> int:
    report = build_bibliography()
    print(
        f"Wrote {report['total_entries']} entries to {report['bib_path']} "
        f"(cited={report['cited_entries']}, chapter_only={report['chapter_only_entries']}, "
        f"placeholders={len(report['placeholder_entries'])}, "
        f"verified_links={report['verified_inline_links']})."
    )
    if report["case_variants"]:
        print(f"Case variants detected: {report['case_variants']}")
    if report["chapter_anomalies"]:
        print(f"Chapter bibliography anomalies: {report['chapter_anomalies']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
