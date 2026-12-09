# -*- coding: utf-8 -*-
"""Deterministic QA screener for ORCA 7.0 zh_CN .po translations.

Checks non-obsolete entries across g1..g4 (or --all) for untranslated/fuzzy entries,
protected-markup token parity, CJK spacing, ORCA module name preservation, known
mistranslations, untranslated English prose residue, numeric mismatches, and
polarity inversions.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

import polib

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from po_workflow import mask_protected, stable_id, token_multiset
from translate_po import LOCALE, partition_all_po_files

ORCA_PROPER_NAMES = (
    "ORCA",
    "SURFF",
    "MOIST",
    "GOSTSHYP",
    "GOAT",
    "SHARK",
    "DOCKER",
    "DRACO",
    "OPI",
    "LEDAW",
    "SOLVATOR",
    "AutoCI",
    "CrystalPrep",
    "AutoDeltaSCF",
    "ROPT2",
    "CSF-ROPT2",
    "BUPO",
    "HFLD",
    "ADFT",
)

CRITICAL_CHECKS = {
    "untranslated",
    "fuzzy",
    "token_parity",
    "cjk_cjk_space",
    "orca_name_lost",
    "known_mistranslation",
    "english_prose_residue",
    "polarity_suspect",
}

_CJK_CJK_SPACE_RE = re.compile(r"[\u4e00-\u9fff][ \t]+[\u4e00-\u9fff]")
_CJK_ASCII_SERIOUS_RE = re.compile(r"[\u4e00-\u9fff][A-Za-z]{2,}|[A-Za-z]{2,}[\u4e00-\u9fff]")
_CJK_ASCII_ANY_RE = re.compile(r"[\u4e00-\u9fff][A-Za-z0-9]|[A-Za-z0-9][\u4e00-\u9fff]")
_HAS_CJK_RE = re.compile(r"[\u4e00-\u9fff]")

_EN_RUN_RE = re.compile(
    r"(?:^|(?<=[\s(\"'“‘（]))"
    r"([A-Za-z]{2,}(?:[-'][A-Za-z]+)*(?:[ \t,;:]+(?:[A-Za-z]{1,}(?:[-'][A-Za-z]+)*)){7,})"
)
_LATEX_CMD_RE = re.compile(r"\\[A-Za-z]+")
_ELEMENT_RANGE_RE = re.compile(r"\b[A-Z][a-z]?--[A-Z][a-z]?\b")
_INSTITUTION_SKIP_RE = re.compile(
    r"(?:Max-Planck-Institut|MPI für Kohlenforschung|FACCTs GmbH|Kaiser-Wilhelm-Platz|Additional contributions)"
)

_SECTION_CIT_RE = re.compile(
    r"\b(?:Section|Chapter|Table|Figure|Eq\.?|Equation|Ref\.?|Listing)\s+\d+(?:\.\d+)*"
    r"|\[\d+(?:[-,]\d+)*\]",
    flags=re.IGNORECASE,
)
_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9.])(\d+\.\d+|\d{2,})(?![A-Za-z0-9.])")

_NEGATION_EN_RE = re.compile(
    r"\b(?:cannot|can't|never|must not|should not|do not|don't|unable to|impossible to)\b",
    flags=re.IGNORECASE,
)
_NEGATION_ZH_RE = re.compile(r"[不未无勿禁免非莫别绝没]|很难")
_PAPER_CITATION_RE = re.compile(r"^(?:[A-Z]\.\s*){1,3}[A-Za-z\-]+(?:,\s*(?:[A-Z]\.\s*){1,3}[A-Za-z\-]+)*.*:")


def _find_english_prose_residue(po_rel: str, msgid: str, msgstr: str) -> str | None:
    if po_rel in ("bibliography.po", "contents/preface/howtocite.po"):
        return None
    if _INSTITUTION_SKIP_RE.search(msgid) or _PAPER_CITATION_RE.match(msgid.strip()):
        return None
    cleaned = mask_protected(msgstr)
    cleaned = _LATEX_CMD_RE.sub(" ", cleaned)
    cleaned = _ELEMENT_RANGE_RE.sub(" ", cleaned)
    for match in _EN_RUN_RE.finditer(cleaned):
        phrase = match.group(1).strip()
        words = re.findall(r"[A-Za-z]+", phrase)
        lowercase_words = [w for w in words if w.islower() and len(w) >= 2]
        if len(words) >= 8 and len(lowercase_words) >= 3:
            return phrase[:120]
    return None


def _find_missing_numbers(msgid: str, msgstr: str) -> list[str]:
    src = _SECTION_CIT_RE.sub(" ", mask_protected(msgid))
    dst_norm = mask_protected(msgstr).replace(",", "")
    missing: list[str] = []
    seen: set[str] = set()
    for match in _NUMBER_RE.finditer(src):
        num = match.group(1)
        if num in seen:
            continue
        seen.add(num)
        if "." not in num:
            val = int(num)
            if val <= 10 or (1900 <= val <= 2099):
                continue
        if num in dst_norm:
            continue
        if "." not in num and int(num) >= 10000 and int(num) % 10000 == 0:
            wan = f"{int(num) // 10000}"
            if f"{wan}万" in dst_norm or f"{wan} 万" in dst_norm:
                continue
        missing.append(num)
    return missing


def _check_known_mistranslations(msgid: str, msgstr: str) -> list[str]:
    low_en = msgid.lower()
    hits: list[str] = []
    if "diabatic" in low_en and "双原子" in msgstr:
        hits.append("diabatic->双原子")
    if "improper" in low_en and "nonbonded" not in low_en and "non-bonded" not in low_en and "非键" in msgstr:
        hits.append("improper->非键")
    if "anti-hermitian" in low_en and "反对称厄米" in msgstr:
        hits.append("anti-hermitian->反对称厄米")
    if ("bin-sort" in low_en or "bin sort" in low_en) and "二进制排序" in msgstr:
        hits.append("bin-sort->二进制排序")
    if "spin-opposite-scaled" in low_en and "反自旋" in msgstr:
        hits.append("spin-opposite-scaled->反自旋")
    if re.search(r"\bORCA\s*7(?:\.0)?\b", msgid) and "6" not in msgid and re.search(r"ORCA\s*6(?:\.1)?", msgstr):
        hits.append("ORCA7->ORCA6_leak")
    return hits


def _check_polarity(msgid: str, msgstr: str) -> list[str]:
    low_en = msgid.lower()
    hits: list[str] = []
    if "harm less" in low_en and ("更大" in msgstr or "更多" in msgstr):
        hits.append("harm_less->更大/更多")
    if _HAS_CJK_RE.search(msgstr) and _NEGATION_EN_RE.search(msgid) and not _NEGATION_ZH_RE.search(msgstr):
        hits.append("negation_missing")
    return hits


def screen_groups(target_groups: list[str]) -> dict:
    partitioned = partition_all_po_files(LOCALE)
    group_stats: dict[str, dict] = {}
    overall_counts: collections.Counter = collections.Counter()
    findings: list[dict] = []

    for group in target_groups:
        g_counts: collections.Counter = collections.Counter()
        g_files = partitioned[group]
        g_entries = 0
        g_populated = 0

        for rel in g_files:
            po = polib.pofile(str(LOCALE / rel))
            for entry in po:
                if entry.obsolete:
                    continue
                g_entries += 1
                eid = stable_id(rel, entry.msgctxt, entry.msgid)
                issues: list[tuple[str, str]] = []

                if not entry.msgstr.strip():
                    issues.append(("untranslated", ""))
                    if entry.fuzzy:
                        issues.append(("fuzzy", ""))
                else:
                    g_populated += 1
                    if entry.fuzzy:
                        issues.append(("fuzzy", ""))

                    if token_multiset(entry.msgid) != token_multiset(entry.msgstr):
                        issues.append(("token_parity", "token_multiset mismatch"))

                    masked_dst = mask_protected(entry.msgstr)
                    cjk_sp = _CJK_CJK_SPACE_RE.findall(masked_dst)
                    if cjk_sp:
                        issues.append(("cjk_cjk_space", ", ".join(cjk_sp[:4])))

                    all_gaps = _CJK_ASCII_ANY_RE.findall(masked_dst)
                    if all_gaps:
                        serious_gaps = _CJK_ASCII_SERIOUS_RE.findall(masked_dst)
                        kind_detail = (
                            f"serious={serious_gaps[:3]}"
                            if serious_gaps
                            else f"minor={all_gaps[:3]}"
                        )
                        issues.append(("cjk_ascii_gap", kind_detail))
                        if serious_gaps:
                            g_counts["cjk_ascii_gap_serious"] += 1
                            overall_counts["cjk_ascii_gap_serious"] += 1
                        else:
                            g_counts["cjk_ascii_gap_minor"] += 1
                            overall_counts["cjk_ascii_gap_minor"] += 1

                    lost_names = [
                        name for name in ORCA_PROPER_NAMES
                        if re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", entry.msgid)
                        and name not in entry.msgstr
                    ]
                    if lost_names:
                        issues.append(("orca_name_lost", ", ".join(lost_names)))

                    mistrans = _check_known_mistranslations(entry.msgid, entry.msgstr)
                    if mistrans:
                        issues.append(("known_mistranslation", ", ".join(mistrans)))

                    residue = _find_english_prose_residue(rel, entry.msgid, entry.msgstr)
                    if residue:
                        issues.append(("english_prose_residue", residue))

                    missing_nums = _find_missing_numbers(entry.msgid, entry.msgstr)
                    if missing_nums:
                        issues.append(("number_mismatch", ", ".join(missing_nums[:5])))

                    polarity = _check_polarity(entry.msgid, entry.msgstr)
                    if polarity:
                        issues.append(("polarity_suspect", ", ".join(polarity)))

                for check_name, detail in issues:
                    g_counts[check_name] += 1
                    overall_counts[check_name] += 1
                    findings.append({
                        "group": group,
                        "po": rel,
                        "id": eid,
                        "check": check_name,
                        "severity": "critical" if check_name in CRITICAL_CHECKS else "warning",
                        "detail": detail,
                        "msgid": entry.msgid[:160],
                        "msgstr": entry.msgstr[:160],
                    })

        group_stats[group] = {
            "files": len(g_files),
            "entries": g_entries,
            "populated": g_populated,
            "counts": dict(sorted(g_counts.items())),
        }

    critical_total = sum(overall_counts[c] for c in CRITICAL_CHECKS)
    return {
        "groups_scanned": target_groups,
        "total_files": sum(group_stats[g]["files"] for g in target_groups),
        "total_entries": sum(group_stats[g]["entries"] for g in target_groups),
        "total_populated": sum(group_stats[g]["populated"] for g in target_groups),
        "critical_issues": critical_total,
        "summary_counts": dict(sorted(overall_counts.items())),
        "by_group": group_stats,
        "findings": findings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic QA screener for ORCA 7.0 zh_CN .po files")
    sel = parser.add_mutually_exclusive_group()
    sel.add_argument("--group", choices=["g1", "g2", "g3", "g4"], default=None, help="Screen one group")
    sel.add_argument("--all", action="store_true", help="Screen all 4 groups (default)")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON report output path")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any critical issues are found")
    args = parser.parse_args()

    target_groups = [args.group] if args.group else ["g1", "g2", "g3", "g4"]
    report = screen_groups(target_groups)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    compact = {
        "groups_scanned": report["groups_scanned"],
        "total_files": report["total_files"],
        "total_entries": report["total_entries"],
        "total_populated": report["total_populated"],
        "critical_issues": report["critical_issues"],
        "summary_counts": report["summary_counts"],
        "by_group": report["by_group"],
    }
    print(json.dumps(compact, ensure_ascii=False, indent=2))

    if args.strict and report["critical_issues"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
