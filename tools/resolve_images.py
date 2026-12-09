"""Resolve and copy upstream images into docs/source/ deterministically."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import posixpath
import re
import shutil
import sys
from typing import Any

from bs4 import BeautifulSoup

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.upstream_config import DOCS_SOURCE_DIR, SKIP_SOURCE_DOCS, UPSTREAM_DIR

MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
DIR_IMAGE_RE = re.compile(r"^[ \t]*[`\:]{3,}\{(?:figure|image)\}[ \t]+([^\s\n]+)", re.M)
RAW_HTML_IMG_RE = re.compile(
    r"(<img\b[^>]*\bsrc=[\"'])([^\"']+)([\"'][^>]*>)",
    re.I,
)
FENCE_OPEN_RE = re.compile(r"^([ \t]*)([`\:]{3,})\{([^}]+)\}(.*)$")


@dataclass(frozen=True)
class ImageRef:
    """Single image reference found in a Markdown source file."""

    kind: str  # "markdown" | "directive" | "html"
    ref: str
    line: int
    latex_only: bool


def _latex_only_line_mask(lines: list[str]) -> list[bool]:
    """Return a per-line boolean mask indicating lines inside `{only} latex` blocks."""
    mask = [False] * len(lines)
    stack: list[tuple[str, int, str]] = []  # (char, length, directive_name)

    for idx, line in enumerate(lines):
        stripped = line.lstrip()
        m = FENCE_OPEN_RE.match(line)
        if m:
            fence = m.group(2)
            directive = m.group(3).strip().lower()
            arg = m.group(4).strip().lower()
            is_latex = directive == "only" and arg == "latex"
            stack.append((fence[0], len(fence), "only_latex" if is_latex else directive))
            mask[idx] = any(item[2] == "only_latex" for item in stack)
            continue

        if stack:
            top_char, top_len, _ = stack[-1]
            if (
                stripped
                and all(ch == top_char for ch in stripped)
                and len(stripped) >= top_len
            ):
                mask[idx] = any(item[2] == "only_latex" for item in stack)
                stack.pop()
                continue

        mask[idx] = any(item[2] == "only_latex" for item in stack)
    return mask


def extract_image_refs(text: str) -> list[ImageRef]:
    """Extract all Markdown, MyST directive, and raw HTML image references from text."""
    lines = text.splitlines()
    latex_mask = _latex_only_line_mask(lines)
    refs: list[ImageRef] = []

    for lineno, line in enumerate(lines, start=1):
        in_latex = latex_mask[lineno - 1]
        for m in MD_IMAGE_RE.finditer(line):
            target = m.group(1).strip()
            if not target.startswith(("http://", "https://", "data:")):
                refs.append(ImageRef("markdown", target, lineno, in_latex))
        dm = DIR_IMAGE_RE.match(line)
        if dm:
            target = dm.group(1).strip()
            if not target.startswith(("http://", "https://", "data:")):
                refs.append(ImageRef("directive", target, lineno, in_latex))
        for hm in RAW_HTML_IMG_RE.finditer(line):
            target = hm.group(2).strip()
            if not target.startswith(("http://", "https://", "data:")):
                refs.append(ImageRef("html", target, lineno, in_latex))

    return refs


def rel_prefix_for_doc(doc_rel: str) -> str:
    """Return relative '../' prefix from doc_rel (without extension) to docs/source root."""
    parent = posixpath.dirname(doc_rel)
    if not parent or parent == ".":
        return ""
    depth = len(parent.split("/"))
    return "../" * depth


def rewrite_raw_html_images(text: str, doc_rel: str) -> tuple[str, list[dict[str, str]]]:
    """Rewrite raw HTML `<img src=".../_images/<name>">` to `_static/upstream_images/<name>`."""
    prefix = rel_prefix_for_doc(doc_rel)
    changes: list[dict[str, str]] = []

    def _replace(match: re.Match[str]) -> str:
        src = match.group(2)
        if "_images/" not in src:
            return match.group(0)
        name = src.split("_images/", 1)[1]
        new_src = f"{prefix}_static/upstream_images/{name}"
        if new_src != src:
            changes.append({"from": src, "to": new_src, "file": name})
        return f"{match.group(1)}{new_src}{match.group(3)}"

    updated = RAW_HTML_IMG_RE.sub(_replace, text)
    return updated, changes


def parse_html_article_images(html_path: Path) -> list[str]:
    """Extract ordered `_images/<file>` filenames from an upstream HTML page main article."""
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
    main = soup.select_one("article") or soup.select_one('div[role="main"]')
    if main is None:
        return []
    found: list[str] = []
    for img in main.select("img"):
        src = img.get("src", "")
        if "_images/" in src:
            found.append(src.split("_images/", 1)[1])
    return found


def _match_upstream_image(
    ref: str,
    html_imgs: list[str],
    used_indices: set[int],
) -> str | None:
    """Match a source image ref against ordered HTML `_images/<file>` candidates."""
    base = posixpath.basename(ref)
    if base.endswith(".*"):
        stem = base[:-2]
        req_ext = None
    else:
        stem = Path(base).stem
        req_ext = Path(base).suffix.lower() or None

    suffix_re = re.compile(rf"^{re.escape(stem)}\d*$")

    # Prefer unused exact stem matches first, then unused numbered-collision matches,
    # then already-used matches (e.g. duplicate reference on the same page or html+latex pair).
    for allow_used in (False, True):
        for exact_only in (True, False):
            for idx, candidate in enumerate(html_imgs):
                if not allow_used and idx in used_indices:
                    continue
                cand_path = Path(candidate)
                if req_ext and cand_path.suffix.lower() != req_ext:
                    continue
                matched = cand_path.stem == stem if exact_only else bool(suffix_re.match(cand_path.stem))
                if matched:
                    used_indices.add(idx)
                    return candidate
    return None


def resolve_all_images(
    source_dir: Path = DOCS_SOURCE_DIR,
    upstream_dir: Path = UPSTREAM_DIR,
) -> dict[str, Any]:
    """Resolve and copy all images referenced by `.md` docs under `source_dir`."""
    upstream_images_dir = upstream_dir / "_images"
    if not upstream_images_dir.is_dir():
        raise FileNotFoundError(f"Missing upstream images directory: {upstream_images_dir}")

    staged_raw_dir = source_dir / "_static" / "upstream_images"
    staged_raw_dir.mkdir(parents=True, exist_ok=True)

    resolved_targets: dict[str, str] = {}
    staged_raw_files: dict[str, str] = {}
    latex_only_skipped: list[dict[str, Any]] = []
    unresolved_errors: list[str] = []
    total_refs = 0

    for md_path in sorted(source_dir.rglob("*.md")):
        rel_md = md_path.relative_to(source_dir).as_posix()
        if rel_md in SKIP_SOURCE_DOCS:
            continue

        text = md_path.read_text(encoding="utf-8")
        refs = extract_image_refs(text)
        if not refs:
            continue

        doc_rel = rel_md[: -len(".md")]
        doc_dir = posixpath.dirname(doc_rel)
        html_path = upstream_dir / f"{doc_rel}.html"
        html_imgs = parse_html_article_images(html_path) if html_path.is_file() else []
        used_indices: set[int] = set()

        for item in refs:
            total_refs += 1
            if item.kind == "html":
                if "_images/" in item.ref:
                    img_name = item.ref.split("_images/", 1)[1]
                elif "_static/upstream_images/" in item.ref:
                    img_name = item.ref.split("_static/upstream_images/", 1)[1]
                else:
                    if not item.latex_only:
                        unresolved_errors.append(
                            f"{rel_md}:{item.line}: unsupported raw HTML <img src={item.ref!r}>"
                        )
                    continue

                src_file = upstream_images_dir / img_name
                if not src_file.is_file():
                    if item.latex_only:
                        latex_only_skipped.append(
                            {"doc": rel_md, "line": item.line, "ref": item.ref}
                        )
                        continue
                    unresolved_errors.append(
                        f"{rel_md}:{item.line}: missing upstream raw image {src_file}"
                    )
                    continue

                dest_file = staged_raw_dir / img_name
                shutil.copy2(src_file, dest_file)
                staged_raw_files[img_name] = dest_file.relative_to(source_dir).as_posix()
                continue

            matched = _match_upstream_image(item.ref, html_imgs, used_indices)
            if matched is None:
                # Fallback: check directly in upstream/_images by exact basename (if non-wildcard)
                base = posixpath.basename(item.ref)
                if not base.endswith(".*") and (upstream_images_dir / base).is_file():
                    matched = base
                elif item.latex_only:
                    latex_only_skipped.append(
                        {"doc": rel_md, "line": item.line, "ref": item.ref}
                    )
                    continue
                else:
                    unresolved_errors.append(
                        f"{rel_md}:{item.line}: could not resolve image ref {item.ref!r}"
                    )
                    continue

            src_file = upstream_images_dir / matched
            if not src_file.is_file():
                unresolved_errors.append(
                    f"{rel_md}:{item.line}: upstream image missing on disk: {src_file}"
                )
                continue

            target_rel = posixpath.normpath(posixpath.join(doc_dir, item.ref))
            if target_rel.endswith(".*"):
                target_rel = target_rel[:-2] + Path(matched).suffix

            dest_file = source_dir / target_rel
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_file, dest_file)
            resolved_targets[target_rel] = matched

    if unresolved_errors:
        joined = "\n  ".join(unresolved_errors)
        raise RuntimeError(f"Unresolved HTML-visible image references:\n  {joined}")

    return {
        "total_refs_scanned": total_refs,
        "resolved_doc_images": len(resolved_targets),
        "staged_raw_html_images": len(staged_raw_files),
        "staged_raw_files": sorted(staged_raw_files),
        "latex_only_skipped": latex_only_skipped,
    }


def main() -> int:
    report = resolve_all_images()
    print(
        f"Resolved {report['resolved_doc_images']} doc image(s) and "
        f"{report['staged_raw_html_images']} raw HTML image(s) "
        f"(scanned {report['total_refs_scanned']} ref(s); "
        f"latex-only skipped: {len(report['latex_only_skipped'])})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
