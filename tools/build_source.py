"""Deterministic offline builder from upstream/ cache into docs/source/."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import sys
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.build_bibliography import build_bibliography
from tools.resolve_images import resolve_all_images, rewrite_raw_html_images
from tools.upstream_config import (
    DOCS_BUILD_DIR,
    DOCS_SOURCE_DIR,
    HAND_MAINTAINED_SOURCE_FILES,
    SKIP_SOURCE_DOCS,
    UPSTREAM_DIR,
)

GENERATED_DIRS = ("contents", "images", "_static/upstream_images")
GENERATED_FILES = (
    "index.md",
    "bibliography.md",
    "bibliography.bib",
    "html_versions.md",
    "_static/orca.svg",
)

BIB_DIRECTIVE_RE = re.compile(
    r"(?P<fence>[`:]{3,})\{bibliography\}(?P<target>[^\n]*)\n(?P<body>.*?)^[ \t]*(?P=fence)[ \t]*$",
    re.M | re.S,
)
LOWERCASE_FILTER_RE = re.compile(r"^(:filter:\s*)false(\s*)$", re.M)
INDEX_DUP_BIB_RE = re.compile(
    r"(?m)^(?P<fence>`{3,})\{bibliography\}\n:filter:\s*cited\n(?P=fence)[ \t]*\n?"
)
INDEX_HTML_VERSIONS_TOCTREE_RE = re.compile(
    r"(?m)^(?P<fence>`{3,})\{toctree\}\n(?::[^\n]*\n)*\n*html_versions\n(?P=fence)[ \t]*\n?"
)


def clean_generated_source(source_dir: Path = DOCS_SOURCE_DIR) -> list[str]:
    """Remove stale generated directories and files while preserving hand-maintained files."""
    removed: list[str] = []

    for rel_dir in GENERATED_DIRS:
        target = source_dir / rel_dir
        if target.exists():
            shutil.rmtree(target)
            removed.append(rel_dir)

    for rel_file in GENERATED_FILES:
        if rel_file in HAND_MAINTAINED_SOURCE_FILES:
            continue
        target = source_dir / rel_file
        if target.exists():
            target.unlink()
            removed.append(rel_file)

    return removed


def copy_static_assets(
    upstream_dir: Path = UPSTREAM_DIR,
    source_dir: Path = DOCS_SOURCE_DIR,
) -> list[str]:
    """Copy deterministic static assets (such as orca.svg) from upstream/_static/."""
    copied: list[str] = []
    orca_svg = upstream_dir / "_static" / "orca.svg"
    if not orca_svg.is_file():
        raise FileNotFoundError(f"Missing upstream static logo: {orca_svg}")

    dest = source_dir / "_static" / "orca.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(orca_svg, dest)
    copied.append("_static/orca.svg")
    return copied


def transform_source_text(rel_md: str, text: str) -> tuple[str, list[dict[str, Any]]]:
    """Apply minimal deterministic transforms needed for clean Sphinx HTML & gettext builds."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    transforms: list[dict[str, Any]] = []
    doc_rel = rel_md[: -len(".md")]

    # 1. index.md: normalize double-slash toctree path & scope duplicate {bibliography} to latex.
    if rel_md == "index.md":
        if "contents/structurereactivity//index_structurereactivity" in normalized:
            normalized = normalized.replace(
                "contents/structurereactivity//index_structurereactivity",
                "contents/structurereactivity/index_structurereactivity",
            )
            transforms.append(
                {
                    "doc": rel_md,
                    "type": "normalize_toctree_double_slash",
                    "detail": "contents/structurereactivity//index_structurereactivity -> contents/structurereactivity/index_structurereactivity",
                }
            )

        updated, count = INDEX_HTML_VERSIONS_TOCTREE_RE.subn("", normalized)
        if count:
            normalized = updated
            transforms.append(
                {
                    "doc": rel_md,
                    "type": "remove_index_html_versions_toctree",
                    "count": count,
                }
            )

        updated, count = INDEX_DUP_BIB_RE.subn(
            "<!-- Duplicate bibliography removed; rendered in bibliography.md -->\n",
            normalized,
        )
        if count:
            normalized = updated
            transforms.append(
                {
                    "doc": rel_md,
                    "type": "remove_index_duplicate_bibliography",
                    "count": count,
                }
            )

    # 2. Normalize `:filter: false` -> `:filter: False` so sphinxcontrib-bibtex 2.7 AST
    #    evaluates `False` cleanly without syntax warnings while preserving listed-only keys.
    if "{bibliography}" in normalized:
        def _fix_bib_filter(match: re.Match[str]) -> str:
            body, n = LOWERCASE_FILTER_RE.subn(r"\1False\2", match.group("body"))
            if n:
                transforms.append(
                    {
                        "doc": rel_md,
                        "type": "normalize_bib_filter_false_to_False",
                        "count": n,
                    }
                )
            return (
                f"{match.group('fence')}{{bibliography}}{match.group('target')}\n"
                f"{body}{match.group('fence')}"
            )

        normalized = BIB_DIRECTIVE_RE.sub(_fix_bib_filter, normalized)

    # 3. Rewrite raw HTML `<img src=".../_images/<name>">` to staged `_static/upstream_images/`.
    if "<img" in normalized.lower() and "_images/" in normalized:
        normalized, img_changes = rewrite_raw_html_images(normalized, doc_rel)
        if img_changes:
            transforms.append(
                {
                    "doc": rel_md,
                    "type": "rewrite_raw_html_img_src",
                    "changes": img_changes,
                }
            )

    return normalized, transforms


def build_source(
    upstream_dir: Path = UPSTREAM_DIR,
    source_dir: Path = DOCS_SOURCE_DIR,
    build_dir: Path = DOCS_BUILD_DIR,
) -> dict[str, Any]:
    """Build `docs/source/` deterministically from `upstream/` and write `sync_report.json`."""
    upstream_sources = upstream_dir / "_sources"
    if not upstream_sources.is_dir():
        raise FileNotFoundError(f"Missing upstream _sources directory: {upstream_sources}")

    removed = clean_generated_source(source_dir)
    copied_static = copy_static_assets(upstream_dir, source_dir)

    docs_converted = 0
    docs_skipped: list[str] = []
    all_transforms: list[dict[str, Any]] = []

    for src_path in sorted(upstream_sources.rglob("*.md.txt")):
        rel_txt = src_path.relative_to(upstream_sources).as_posix()
        rel_md = rel_txt[: -len(".txt")]
        if rel_md in SKIP_SOURCE_DOCS:
            docs_skipped.append(rel_md)
            continue
        if rel_md in HAND_MAINTAINED_SOURCE_FILES:
            raise RuntimeError(
                f"Refusing to overwrite hand-maintained file {rel_md} from upstream"
            )

        raw_text = src_path.read_text(encoding="utf-8")
        transformed_text, transforms = transform_source_text(rel_md, raw_text)
        all_transforms.extend(transforms)

        dest_path = source_dir / rel_md
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_text(transformed_text, encoding="utf-8", newline="\n")
        docs_converted += 1

    image_report = resolve_all_images(source_dir=source_dir, upstream_dir=upstream_dir)
    bib_report = build_bibliography(source_dir=source_dir, upstream_dir=upstream_dir)

    anomalies: list[str] = []
    if image_report["latex_only_skipped"]:
        anomalies.append(
            f"{len(image_report['latex_only_skipped'])} latex-only image ref(s) absent from HTML _images"
        )
    if bib_report["placeholder_entries"]:
        anomalies.append(
            f"{len(bib_report['placeholder_entries'])} placeholder bibliography key(s)"
        )
    if bib_report["case_variants"]:
        anomalies.append(
            f"{len(bib_report['case_variants'])} citation key case variant(s)"
        )
    anomalies.extend(bib_report["chapter_anomalies"])

    report = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cleaned_entries": removed,
        "copied_static_assets": copied_static,
        "docs_converted": docs_converted,
        "docs_skipped": docs_skipped,
        "transforms_applied": all_transforms,
        "images": image_report,
        "bibliography": bib_report,
        "anomalies": anomalies,
    }

    build_dir.mkdir(parents=True, exist_ok=True)
    report_path = build_dir / "sync_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    return report


def main() -> int:
    report = build_source()
    print(
        f"Built docs/source/: {report['docs_converted']} docs converted "
        f"(skipped {len(report['docs_skipped'])}), "
        f"{report['images']['resolved_doc_images']} doc images + "
        f"{report['images']['staged_raw_html_images']} raw HTML images, "
        f"{report['bibliography']['total_entries']} bib entries, "
        f"{len(report['transforms_applied'])} transforms."
    )
    if report["anomalies"]:
        print("Anomalies:", report["anomalies"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
