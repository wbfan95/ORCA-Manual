# -*- coding: utf-8 -*-
"""Read-only catalog checks, with optional refreshed progress and HTML checks."""
from __future__ import annotations

import argparse
import collections
import gettext
import json
import sys
from pathlib import Path

import polib

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from po_workflow import stable_id, token_multiset

ROOT = Path(__file__).resolve().parents[1]


def _token_exceptions() -> dict[str, set[str]]:
    """Individually approved protected-markup removals, keyed by stable entry id."""
    path = ROOT / "docs/locale/token_exceptions.json"
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    out: dict[str, set[str]] = {}
    for exc in data.get("exceptions", []):
        out.setdefault(exc.get("id", ""), set()).add(exc.get("token"))
    return out


def _markup_ok(e: polib.POEntry, rel: Path, token_exc: dict[str, set[str]]) -> bool:
    """Protected-token parity on populated msgstr."""
    src = token_multiset(e.msgid)
    dst = token_multiset(e.msgstr)
    if src == dst:
        return True
    rel_str = str(rel).replace("\\", "/")
    allowed = token_exc.get(stable_id(rel_str, e.msgctxt, e.msgid), set())
    if not allowed:
        return False
    for tok, n in src.items():
        if tok not in allowed and dst.get(tok, 0) < n:
            return False
    for tok, n in dst.items():
        if src.get(tok, 0) < n:
            return False
    return True


def _has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in text)


def check(html: bool = False, allow_untranslated: bool = False) -> dict:
    locale = ROOT / "docs/locale/zh_CN/LC_MESSAGES"
    templates = ROOT / "docs/_build/gettext"
    build_zh = ROOT / "docs/_build/html_zh"
    build_en = ROOT / "docs/_build/html"
    token_exc = _token_exceptions()

    errors: list[dict] = []
    chapters: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    total = translated = fuzzy_count = empty_count = 0
    files = 0
    mo_differences = 0
    html_stale = 0

    for path in sorted(locale.rglob("*.po")):
        rel = path.relative_to(locale)
        rel_str = str(rel).replace("\\", "/")
        files += 1
        entries = [e for e in polib.pofile(str(path)) if not e.obsolete]
        chapter = rel.parts[1] if len(rel.parts) > 1 and rel.parts[0] == "contents" else "root_pages"

        pott = templates / rel.with_suffix(".pot")
        if pott.exists():
            expected = {(e.msgctxt or "", e.msgid) for e in polib.pofile(str(pott)) if not e.obsolete}
            actual = {(e.msgctxt or "", e.msgid) for e in entries}
            if actual != expected:
                errors.append({
                    "file": rel_str,
                    "kind": "pot_keys",
                    "missing": len(expected - actual),
                    "extra": len(actual - expected),
                })
        else:
            errors.append({"file": rel_str, "kind": "missing_pot"})

        catalog = None
        mo_path = path.with_suffix(".mo")
        if mo_path.exists():
            with mo_path.open("rb") as f:
                catalog = gettext.GNUTranslations(f)
        else:
            errors.append({"file": rel_str, "kind": "missing_mo"})

        for e in entries:
            total += 1
            chapters[chapter]["total"] += 1
            if e.fuzzy:
                fuzzy_count += 1
                errors.append({"file": rel_str, "kind": "fuzzy_entry", "source": e.msgid[:120]})

            is_populated = bool(e.msgstr.strip()) and not e.fuzzy
            if is_populated:
                translated += 1
                chapters[chapter]["translated"] += 1
                if not _markup_ok(e, rel, token_exc):
                    errors.append({
                        "file": rel_str,
                        "kind": "protected_markup",
                        "id": stable_id(rel_str, e.msgctxt, e.msgid),
                        "source": e.msgid[:120],
                    })
                if catalog:
                    current = catalog.pgettext(e.msgctxt, e.msgid) if e.msgctxt else catalog.gettext(e.msgid)
                    if current != e.msgstr:
                        mo_differences += 1
            else:
                if not e.fuzzy:
                    empty_count += 1
                if not allow_untranslated and not e.fuzzy:
                    errors.append({"file": rel_str, "kind": "untranslated", "source": e.msgid[:120]})
                if catalog and not e.fuzzy:
                    key = f"{e.msgctxt}\x04{e.msgid}" if e.msgctxt else e.msgid
                    if key in catalog._catalog and catalog._catalog[key] != "":
                        mo_differences += 1

        if html:
            target = build_zh / rel.with_suffix(".html")
            if not target.exists():
                errors.append({"file": rel_str, "kind": "missing_html_zh"})
            elif path.stat().st_mtime > target.stat().st_mtime + 1:
                html_stale += 1

    if mo_differences:
        errors.append({"kind": "mo_content_differences", "count": mo_differences})

    html_checks: dict[str, bool] = {}
    if html:
        if not build_zh.exists():
            errors.append({"kind": "missing_html_zh_dir"})
        if not build_en.exists():
            errors.append({"kind": "missing_html_en_dir"})
        if build_zh.exists() and build_en.exists():
            from bs4 import BeautifulSoup

            zh_heading_targets = [
                ("contents/essentials/relativistic.html", "相对论计算", "Relativistic Calculations"),
                ("contents/essentials/symmetry.html", "ORCA 与对称性", "ORCA and Symmetry"),
                ("contents/modelchemistries/NEVPT2.html", "N 电子价态微扰理论", "N-Electron Valence State Perturbation Theory"),
                ("contents/spectroscopyproperties/population.html", "布居分析", "Population Analysis"),
                ("contents/utilitiesvisualization/property_file.html", "性质文件", "Property File"),
            ]
            for rel_html, zh_title, en_title in zh_heading_targets:
                zh_file = build_zh / rel_html
                en_file = build_en / rel_html
                if not zh_file.exists():
                    html_checks[f"zh:{rel_html}"] = False
                    errors.append({"file": rel_html, "kind": "missing_zh_html"})
                    continue
                soup_zh = BeautifulSoup(zh_file.read_text(encoding="utf-8"), "html.parser")
                h1_zh = soup_zh.h1.get_text(" ", strip=True) if soup_zh.h1 else ""
                ok_zh = zh_title in h1_zh
                html_checks[f"zh:{rel_html}"] = ok_zh
                if not ok_zh:
                    errors.append({
                        "file": rel_html,
                        "kind": "untranslated_html_heading",
                        "got": h1_zh,
                        "expected_substr": zh_title,
                    })

                if not en_file.exists():
                    html_checks[f"en_clean:{rel_html}"] = False
                    errors.append({"file": rel_html, "kind": "missing_en_html"})
                    continue
                soup_en = BeautifulSoup(en_file.read_text(encoding="utf-8"), "html.parser")
                h1_en = soup_en.h1.get_text(" ", strip=True) if soup_en.h1 else ""
                ok_en = (en_title in h1_en) and (not _has_cjk(h1_en))
                html_checks[f"en_clean:{rel_html}"] = ok_en
                if not ok_en:
                    errors.append({
                        "file": rel_html,
                        "kind": "english_html_contaminated",
                        "got": h1_en,
                    })

            # Verify English root index.html has lang="en" and no Chinese contamination
            en_index = build_en / "index.html"
            zh_index = build_zh / "index.html"
            if en_index.exists():
                en_idx_soup = BeautifulSoup(en_index.read_text(encoding="utf-8"), "html.parser")
                en_lang = (en_idx_soup.html.get("lang") or "").lower() if en_idx_soup.html else ""
                en_h1 = en_idx_soup.h1.get_text(" ", strip=True) if en_idx_soup.h1 else ""
                ok_en_idx = en_lang.startswith("en") and not _has_cjk(en_h1)
                html_checks["en:index_clean"] = ok_en_idx
                if not ok_en_idx:
                    errors.append({"file": "index.html", "kind": "en_index_contaminated", "lang": en_lang, "h1": en_h1})
            if zh_index.exists():
                zh_idx_soup = BeautifulSoup(zh_index.read_text(encoding="utf-8"), "html.parser")
                zh_lang = (zh_idx_soup.html.get("lang") or "").lower() if zh_idx_soup.html else ""
                ok_zh_idx = zh_lang.startswith("zh")
                html_checks["zh:index_lang"] = ok_zh_idx
                if not ok_zh_idx:
                    errors.append({"file": "index.html", "kind": "zh_index_wrong_lang", "lang": zh_lang})

        if html_stale:
            errors.append({"kind": "html_older_than_po", "count": html_stale})

    return {
        "files": files,
        "total": total,
        "translated": translated,
        "untranslated": empty_count,
        "fuzzy": fuzzy_count,
        "allow_untranslated": allow_untranslated,
        "mo_differences": mo_differences,
        "html_stale": html_stale if html else None,
        "chapters": {k: dict(v) for k, v in chapters.items()},
        "html_checks": html_checks,
        "errors": errors,
    }


def write_progress(result: dict) -> None:
    pct = 100.0 * result["translated"] / max(result["total"], 1)
    lines = [
        "# ORCA 7.0 手册 zh_CN 翻译进度",
        "",
        "本表由 `tools/check_translation.py --write-progress` 从当前 PO/MO 生成。",
        "",
        "| 章节 | 已填译文 | 总条目 | 完成率 |",
        "|---|---:|---:|---:|",
    ]
    for ch, c in sorted(result["chapters"].items()):
        t = c.get("translated", 0)
        tot = c.get("total", 0)
        ch_pct = f"{100.0 * t / max(tot, 1):.1f}%"
        lines.append(f"| {ch} | {t} | {tot} | {ch_pct} |")
    lines += [
        f"| **合计** | **{result['translated']}** | **{result['total']}** | **{pct:.1f}%** |",
        "",
        f"- 有效 `.po` 文件数：{result['files']}",
        f"- 未译条目（`msgstr == \"\"`）：{result['untranslated']}",
        f"- 模糊条目（`fuzzy`）：{result['fuzzy']}",
        f"- MO 内容差异：{result['mo_differences']}",
        f"- 检查错误：{len(result['errors'])}",
        "",
    ]
    (ROOT / "docs/locale/PROGRESS.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check ORCA 7.0 zh_CN PO/MO/HTML consistency")
    parser.add_argument("--html", action="store_true", help="Verify docs/_build/html_zh and docs/_build/html")
    parser.add_argument(
        "--allow-untranslated",
        action="store_true",
        help="Allow empty (non-fuzzy) msgstr during incremental translation",
    )
    parser.add_argument("--write-progress", action="store_true", help="Write docs/locale/PROGRESS.md")
    parser.add_argument("--report", type=Path, help="Optional JSON report output path")
    args = parser.parse_args()

    result = check(html=args.html, allow_untranslated=args.allow_untranslated)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.write_progress:
        write_progress(result)

    print(json.dumps({k: v for k, v in result.items() if k != "chapters"}, ensure_ascii=False, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
