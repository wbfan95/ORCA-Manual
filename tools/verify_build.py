"""Comprehensive automated parity and sanity checks for the ORCA 7.0 Sphinx build."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import sys
from typing import Callable
from urllib.parse import unquote, urlparse

from babel.messages import pofile
from bs4 import BeautifulSoup

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.upstream_config import (
    DOCS_BUILD_DIR,
    DOCS_SOURCE_DIR,
    MANIFEST_PATH,
    UPSTREAM_DIR,
)

EXCLUDED_DOCNAMES = {
    "contents/utilitiesvisualization/property_file_list",
    "html_versions",
}
EXPECTED_FEATURE_CARDS = ("DFT", "DLPNO-CC", "Conformers (GOAT)", "SURFF")
SPOT_CHECK_CITATION_PAGES = (
    "contents/modelchemistries/CASSCF.html",
    "contents/essentials/basisset.html",
    "contents/essentials/ri.html",
    "contents/essentials/relativistic.html",
    "contents/essentials/pressuremodels.html",
)


@dataclass
class CheckResult:
    """Outcome of a single verification check."""

    name: str
    passed: bool
    summary: str
    details: list[str] = field(default_factory=list)


class SoupCache:
    """Lazy BeautifulSoup cache so each HTML file is parsed at most once."""

    def __init__(self) -> None:
        self._cache: dict[Path, BeautifulSoup] = {}

    def get(self, path: Path) -> BeautifulSoup:
        resolved = path.resolve()
        soup = self._cache.get(resolved)
        if soup is None:
            text = resolved.read_text(encoding="utf-8", errors="replace")
            soup = BeautifulSoup(text, "html.parser")
            self._cache[resolved] = soup
        return soup


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", "", text)


def _extract_docnames(searchindex_path: Path) -> list[str]:
    text = searchindex_path.read_text(encoding="utf-8")
    match = re.search(r'"docnames"\s*:\s*(\[[^\]]+\])', text)
    if not match:
        raise ValueError(f"Could not find 'docnames' array in {searchindex_path}")
    return json.loads(match.group(1))


def check_zero_warnings(build_dir: Path) -> CheckResult:
    """Verify warnings_html.txt and warnings_gettext.txt exist and are empty."""
    files = [build_dir / "warnings_html.txt", build_dir / "warnings_gettext.txt"]
    issues: list[str] = []
    stats: list[str] = []
    for path in files:
        if not path.is_file():
            issues.append(f"Missing warning log: {path}")
            continue
        size = path.stat().st_size
        content = path.read_text(encoding="utf-8", errors="replace")
        non_empty_lines = [ln for ln in content.splitlines() if ln.strip()]
        stats.append(f"{path.name}={size}B/{len(non_empty_lines)}lines")
        if size > 0 or non_empty_lines:
            issues.append(
                f"{path.name} is non-empty ({size} bytes, {len(non_empty_lines)} lines)"
            )
    return CheckResult(
        name="Zero Sphinx warnings",
        passed=not issues,
        summary=", ".join(stats) if stats else "No warning logs found",
        details=issues,
    )


def check_sync_metadata(build_dir: Path, manifest_path: Path) -> CheckResult:
    """Verify upstream_manifest.json and docs/_build/sync_report.json are clean."""
    issues: list[str] = []
    if not manifest_path.is_file():
        issues.append(f"Missing manifest: {manifest_path}")
        manifest = {}
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    report_path = build_dir / "sync_report.json"
    if not report_path.is_file():
        issues.append(f"Missing sync report: {report_path}")
        report = {}
    else:
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if report.get("anomalies"):
            issues.append(f"sync_report anomalies: {len(report['anomalies'])}")
        bib = report.get("bibliography", {})
        if bib.get("placeholder_entries"):
            issues.append(
                f"bibliography placeholder_entries: {len(bib['placeholder_entries'])}"
            )
        if bib.get("chapter_anomalies"):
            issues.append(
                f"bibliography chapter_anomalies: {len(bib['chapter_anomalies'])}"
            )

    summary = (
        f"manifest docs={manifest.get('doc_count')}, images={manifest.get('image_count')}; "
        f"sync_report docs_converted={report.get('docs_converted')}, "
        f"anomalies={len(report.get('anomalies', []))}"
    )
    return CheckResult(
        name="Manifest & sync_report parity",
        passed=not issues,
        summary=summary,
        details=issues,
    )


def check_page_coverage(html_dir: Path, upstream_dir: Path) -> CheckResult:
    """Verify all expected HTML pages from upstream/searchindex.js exist and are non-empty."""
    searchindex = upstream_dir / "searchindex.js"
    if not searchindex.is_file():
        return CheckResult(
            name="HTML page coverage",
            passed=False,
            summary=f"Missing {searchindex}",
        )

    docnames = _extract_docnames(searchindex)
    expected = {f"{d}.html" for d in docnames if d not in EXCLUDED_DOCNAMES} | {
        "genindex.html",
        "search.html",
    }

    missing: list[str] = []
    empty: list[str] = []
    for rel in sorted(expected):
        target = html_dir / rel
        if not target.is_file():
            missing.append(rel)
        elif target.stat().st_size == 0:
            empty.append(rel)

    if (html_dir / "html_versions.html").exists():
        issues.append("Unexpected html_versions.html exists in built HTML")

    actual_count = sum(1 for _ in html_dir.rglob("*.html"))
    issues = [f"Missing: {rel}" for rel in missing] + [f"Empty: {rel}" for rel in empty]
    return CheckResult(
        name="HTML page coverage",
        passed=not issues,
        summary=(
            f"expected={len(expected)}, present={len(expected) - len(missing) - len(empty)}, "
            f"actual_html_files={actual_count}"
        ),
        details=issues,
    )


def check_genindex(html_dir: Path, soups: SoupCache) -> CheckResult:
    """Verify genindex.html has real generated index links rather than an empty stub."""
    genindex_path = html_dir / "genindex.html"
    if not genindex_path.is_file():
        return CheckResult("Real genindex.html", False, "Missing genindex.html")

    soup = soups.get(genindex_path)
    table_links = soup.select("table.indextable a")
    article_links = soup.select("article a")
    issues: list[str] = []
    if len(table_links) < 500:
        issues.append(f"Expected >= 500 index table links, found {len(table_links)}")

    return CheckResult(
        name="Real genindex.html",
        passed=not issues,
        summary=f"table.indextable links={len(table_links)}, article links={len(article_links)}",
        details=issues,
    )


def check_homepage(html_dir: Path, soups: SoupCache) -> CheckResult:
    """Verify homepage feature cards, logo, zero bib entries, and Download PDF link."""
    index_path = html_dir / "index.html"
    if not index_path.is_file():
        return CheckResult("Homepage (index.html)", False, "Missing index.html")

    soup = soups.get(index_path)
    issues: list[str] = []

    cards = soup.select(".feature-card")
    card_texts = [c.get_text(" ", strip=True) for c in cards]
    if len(cards) != len(EXPECTED_FEATURE_CARDS):
        issues.append(f"Expected {len(EXPECTED_FEATURE_CARDS)} .feature-card elements, found {len(cards)}")
    for expected_title in EXPECTED_FEATURE_CARDS:
        if not any(expected_title in txt for txt in card_texts):
            issues.append(f"Missing feature card title: {expected_title!r}")

    logo_imgs = [
        img.get("src", "")
        for img in soup.select("img")
        if "orca.svg" in (img.get("src") or "")
    ]
    if not logo_imgs:
        issues.append("orca.svg logo <img> not found on index.html")
    else:
        for src in logo_imgs:
            target = (index_path.parent / unquote(urlparse(src).path)).resolve()
            if not target.is_file() or target.stat().st_size == 0:
                issues.append(f"orca.svg target missing or empty: {target}")

    bib_entries = soup.select(".doc-biblioentry")
    citation_dls = soup.select("dl.citation")
    if bib_entries or citation_dls:
        issues.append(
            f"Expected 0 bibliography entries on index.html, found "
            f".doc-biblioentry={len(bib_entries)}, dl.citation={len(citation_dls)}"
        )

    pdf_links = [
        a
        for a in soup.select("a")
        if "Download PDF" in a.get_text(" ", strip=True) and a.get("href")
    ]
    if not pdf_links:
        issues.append("Missing 'Download PDF' link on index.html")

    raw_index_html = index_path.read_text(encoding="utf-8", errors="replace")
    if "html_versions" in raw_index_html:
        issues.append("Unexpected 'html_versions' reference found in index.html")

    sw_scripts = [
        sc.get("src", "")
        for sc in soup.select("script[src]")
        if "sw_cleanup.js" in (sc.get("src") or "")
    ]
    if not sw_scripts:
        issues.append("Missing 'sw_cleanup.js' <script> reference on index.html")
    else:
        for src in sw_scripts:
            target = (index_path.parent / unquote(urlparse(src).path)).resolve()
            if not target.is_file() or target.stat().st_size == 0:
                issues.append(f"sw_cleanup.js target missing or empty: {target}")

    return CheckResult(
        name="Homepage (index.html)",
        passed=not issues,
        summary=(
            f"feature_cards={len(cards)}, orca_svg={len(logo_imgs)}, "
            f"doc_biblioentry={len(bib_entries)}, pdf_links={len(pdf_links)}, "
            f"sw_cleanup={len(sw_scripts)}"
        ),
        details=issues,
    )


def check_bibliography_parity(
    html_dir: Path, upstream_dir: Path, soups: SoupCache
) -> CheckResult:
    """Verify bibliography.html sequential [1]..[N] and inline chapter citation parity."""
    built_bib = html_dir / "bibliography.html"
    up_bib = upstream_dir / "bibliography.html"
    if not built_bib.is_file() or not up_bib.is_file():
        return CheckResult("Bibliography parity", False, "Missing bibliography.html")

    issues: list[str] = []
    b_soup = soups.get(built_bib)
    u_soup = soups.get(up_bib)

    b_labels = [_normalize_ws(el.get_text()) for el in b_soup.select("span.label")]
    u_labels = [_normalize_ws(el.get_text()) for el in u_soup.select("span.label")]
    expected_seq = [f"[{i}]" for i in range(1, len(u_labels) + 1)]

    if not u_labels:
        issues.append("Upstream bibliography.html has 0 span.label entries")
    if len(b_labels) != len(u_labels):
        issues.append(
            f"bibliography.html entry count mismatch: built={len(b_labels)} vs upstream={len(u_labels)}"
        )
    if b_labels != expected_seq:
        issues.append("Built bibliography.html labels are not sequential [1]..[N]")
    if b_labels != u_labels:
        issues.append("Built bibliography.html labels do not match upstream labels")

    # Verify spot-check pages exist and match, plus verify every page with inline citations
    for rel in SPOT_CHECK_CITATION_PAGES:
        if not (html_dir / rel).is_file() or not (upstream_dir / rel).is_file():
            issues.append(f"Spot-check citation page missing: {rel}")

    cited_pages = 0
    matched_pages = 0
    spot_summaries: list[str] = []
    for built_file in sorted(html_dir.rglob("*.html")):
        rel = built_file.relative_to(html_dir).as_posix()
        up_file = upstream_dir / rel
        if not up_file.is_file():
            continue
        bs = soups.get(built_file)
        us = soups.get(up_file)
        b_cites = [
            a.get_text(" ", strip=True)
            for a in bs.select("article span.bibtex-citation a")
        ]
        u_cites = [
            a.get_text(" ", strip=True)
            for a in us.select("article span.bibtex-citation a")
        ]
        if b_cites or u_cites:
            cited_pages += 1
            if b_cites == u_cites:
                matched_pages += 1
                if rel in SPOT_CHECK_CITATION_PAGES:
                    spot_summaries.append(f"{Path(rel).name}({len(b_cites)})")
            else:
                issues.append(
                    f"Inline citation mismatch in {rel}: built={len(b_cites)} vs upstream={len(u_cites)}"
                )

    return CheckResult(
        name="Bibliography parity",
        passed=not issues,
        summary=(
            f"bib_entries={len(b_labels)}/{len(u_labels)} sequential, "
            f"inline_citation_pages={matched_pages}/{cited_pages} exact match, "
            f"spot_checks=[{', '.join(spot_summaries)}]"
        ),
        details=issues,
    )


def check_chapter_bibliography_public(
    html_dir: Path, upstream_dir: Path, soups: SoupCache
) -> CheckResult:
    """Verify contents/appendix/public.html publication list count matches upstream."""
    rel = "contents/appendix/public.html"
    built_path = html_dir / rel
    up_path = upstream_dir / rel
    if not built_path.is_file() or not up_path.is_file():
        return CheckResult("Chapter bibliography (public.html)", False, f"Missing {rel}")

    b_art = soups.get(built_path).select_one("article")
    u_art = soups.get(up_path).select_one("article")
    b_count = len(b_art.select("li[id]")) if b_art else 0
    u_count = len(u_art.select("li[id]")) if u_art else 0
    issues: list[str] = []
    if u_count == 0 or b_count != u_count:
        issues.append(f"li[id] count mismatch in {rel}: built={b_count}, upstream={u_count}")

    return CheckResult(
        name="Chapter bibliography (public.html)",
        passed=not issues,
        summary=f"article li[id] count: built={b_count}, upstream={u_count}",
        details=issues,
    )


def check_property_file_table(
    html_dir: Path, upstream_dir: Path, soups: SoupCache
) -> CheckResult:
    """Verify property_file.html renders the full table matching upstream <tr> count."""
    rel = "contents/utilitiesvisualization/property_file.html"
    built_path = html_dir / rel
    up_path = upstream_dir / rel
    if not built_path.is_file() or not up_path.is_file():
        return CheckResult("Property file table", False, f"Missing {rel}")

    b_rows = len(soups.get(built_path).select("table tr"))
    u_rows = len(soups.get(up_path).select("table tr"))
    issues: list[str] = []
    if u_rows == 0 or b_rows != u_rows:
        issues.append(f"table tr count mismatch in {rel}: built={b_rows}, upstream={u_rows}")

    return CheckResult(
        name="Property file table",
        passed=not issues,
        summary=f"table tr count: built={b_rows}, upstream={u_rows}",
        details=issues,
    )


def check_images_and_parity(
    html_dir: Path, upstream_dir: Path, soups: SoupCache
) -> CheckResult:
    """Verify zero broken local images and built article <img> count >= upstream on every page."""
    total_local_imgs = 0
    pages_compared = 0
    issues: list[str] = []

    for built_file in sorted(html_dir.rglob("*.html")):
        rel = built_file.relative_to(html_dir).as_posix()
        bs = soups.get(built_file)

        for img in bs.select("img"):
            src = img.get("src", "")
            if not src or src.startswith(("http://", "https://", "data:")):
                continue
            total_local_imgs += 1
            clean_src = unquote(urlparse(src).path)
            target = (built_file.parent / clean_src).resolve()
            if not target.is_file() or target.stat().st_size == 0:
                issues.append(f"Broken image in {rel}: src={src!r} -> {target}")
                continue
            head = target.read_bytes()[:64].lstrip().lower()
            if head.startswith((b"<!doctype html", b"<html")):
                issues.append(f"Image is HTML page in {rel}: src={src!r} -> {target}")

        up_file = upstream_dir / rel
        if up_file.is_file():
            pages_compared += 1
            us = soups.get(up_file)
            b_art = bs.select_one("article")
            u_art = us.select_one("article")
            b_cnt = len(b_art.select("img")) if b_art else 0
            u_cnt = len(u_art.select("img")) if u_art else 0
            if b_cnt < u_cnt:
                issues.append(
                    f"Article <img> count regression in {rel}: built={b_cnt} < upstream={u_cnt}"
                )

    return CheckResult(
        name="Local images & per-page count parity",
        passed=not issues,
        summary=(
            f"local_imgs_checked={total_local_imgs}, pages_compared={pages_compared}, "
            f"failures={len(issues)}"
        ),
        details=issues,
    )


def check_rich_elements(html_dir: Path, soups: SoupCache) -> CheckResult:
    """Verify subfigures, flat-table spans, MathJax scripts, and orcainputcompound blocks."""
    issues: list[str] = []

    subfig_targets = (
        "contents/essentials/integralhandling.html",
        "contents/essentials/pressuremodels.html",
    )
    subfig_counts: list[str] = []
    for rel in subfig_targets:
        path = html_dir / rel
        cnt = len(soups.get(path).select(".sphinx-subfigure-grid")) if path.is_file() else 0
        subfig_counts.append(f"{Path(rel).name}={cnt}")
        if cnt == 0:
            issues.append(f"Expected .sphinx-subfigure-grid in {rel}")

    span_targets = (
        "contents/essentials/basics.html",
        "contents/utilitiesvisualization/property_file.html",
    )
    span_counts: list[str] = []
    for rel in span_targets:
        path = html_dir / rel
        cnt = (
            len(soups.get(path).select("td[rowspan], th[rowspan], td[colspan], th[colspan]"))
            if path.is_file()
            else 0
        )
        span_counts.append(f"{Path(rel).name}={cnt}")
        if cnt == 0:
            issues.append(f"Expected rowspan/colspan cells in {rel}")

    compound_targets = (
        "contents/workflowsautomation/compound.html",
        "contents/workflowsautomation/compound_examples.html",
        "contents/workflowsautomation/compounddetails.html",
    )
    compound_total = 0
    for rel in compound_targets:
        path = html_dir / rel
        cnt = (
            len(soups.get(path).select(".highlight-orcainputcompound"))
            if path.is_file()
            else 0
        )
        compound_total += cnt
        if cnt == 0:
            issues.append(f"Expected .highlight-orcainputcompound blocks in {rel}")

    mathjax_pages = 0
    for built_file in html_dir.rglob("*.html"):
        soup = soups.get(built_file)
        if any(
            "tex-mml-chtml.js" in (sc.get("src") or "") or "mathjax" in (sc.get("src") or "").lower()
            for sc in soup.select("script[src]")
        ):
            mathjax_pages += 1
    if mathjax_pages == 0:
        issues.append("No HTML page loads MathJax (tex-mml-chtml.js)")

    return CheckResult(
        name="Subfigures, flat-tables, MathJax, orcainputcompound",
        passed=not issues,
        summary=(
            f"subfigures({', '.join(subfig_counts)}), "
            f"table_spans({', '.join(span_counts)}), "
            f"mathjax_pages={mathjax_pages}, "
            f"orcainputcompound_blocks={compound_total}"
        ),
        details=issues,
    )


def check_gettext_readiness(build_dir: Path, source_dir: Path) -> CheckResult:
    """Verify .pot extraction, translatable msgid count, and conf.py i18n hooks."""
    gettext_dir = build_dir / "gettext"
    issues: list[str] = []
    if not gettext_dir.is_dir():
        return CheckResult("Gettext translation readiness", False, f"Missing {gettext_dir}")

    pot_files = sorted(gettext_dir.rglob("*.pot"))
    total_msgids = 0
    for pot in pot_files:
        with pot.open("rb") as fh:
            catalog = pofile.read_po(fh)
        total_msgids += sum(1 for msg in catalog if msg.id)

    if not pot_files:
        issues.append("No .pot files found in docs/_build/gettext")
    if total_msgids == 0:
        issues.append("Found 0 translatable msgid entries across .pot files")

    conf_path = source_dir / "conf.py"
    if not conf_path.is_file():
        issues.append(f"Missing {conf_path}")
    else:
        conf_text = conf_path.read_text(encoding="utf-8")
        for token in ("READTHEDOCS_LANGUAGE", "locale_dirs", "gettext_compact = False"):
            if token not in conf_text:
                issues.append(f"conf.py missing i18n setting/hook: {token}")

    return CheckResult(
        name="Gettext translation readiness",
        passed=not issues,
        summary=f"pot_files={len(pot_files)}, translatable_msgids={total_msgids}, conf_i18n_hooks=present",
        details=issues,
    )


def run_all_checks(
    build_dir: Path = DOCS_BUILD_DIR,
    source_dir: Path = DOCS_SOURCE_DIR,
    upstream_dir: Path = UPSTREAM_DIR,
    manifest_path: Path = MANIFEST_PATH,
) -> list[CheckResult]:
    """Run the full verification suite and return ordered CheckResult items."""
    html_dir = build_dir / "html"
    soups = SoupCache()
    checks: list[Callable[[], CheckResult]] = [
        lambda: check_zero_warnings(build_dir),
        lambda: check_sync_metadata(build_dir, manifest_path),
        lambda: check_page_coverage(html_dir, upstream_dir),
        lambda: check_genindex(html_dir, soups),
        lambda: check_homepage(html_dir, soups),
        lambda: check_bibliography_parity(html_dir, upstream_dir, soups),
        lambda: check_chapter_bibliography_public(html_dir, upstream_dir, soups),
        lambda: check_property_file_table(html_dir, upstream_dir, soups),
        lambda: check_images_and_parity(html_dir, upstream_dir, soups),
        lambda: check_rich_elements(html_dir, soups),
        lambda: check_gettext_readiness(build_dir, source_dir),
    ]
    return [fn() for fn in checks]


def main() -> int:
    """Execute verification checks, print pass/fail report, and exit 0 iff all pass."""
    results = run_all_checks()
    passed_count = sum(1 for r in results if r.passed)
    failed_count = len(results) - passed_count

    print("ORCA 7.0 Manual Build Verification Report")
    print("=" * 72)
    for res in results:
        status = "PASS" if res.passed else "FAIL"
        print(f"[{status}] {res.name}: {res.summary}")
        for detail in res.details[:20]:
            print(f"       - {detail}")
        if len(res.details) > 20:
            print(f"       ... and {len(res.details) - 20} more issue(s)")
    print("=" * 72)
    print(f"Summary: {passed_count}/{len(results)} checks passed, {failed_count} failed.")
    return 0 if failed_count == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
