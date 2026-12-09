# -*- coding: utf-8 -*-
"""Sphinx gettext (.po) translation workflow for the ORCA 7.0 manual zh_CN build.

Subcommands:
  stats                       per-file translation progress
  export --po PATH --out JSON [--start N --count M]
                              dump untranslated entries to a work file for an agent
  export_many --po P1,P2 --out JSON
                              dump untranslated entries from multiple .po files
  import --po PATH --trans JSON [--report JSON]
                              apply agent translations (msgid->msgstr) with validation
  compile                     compile all .po to .mo (sphinx-intl build)

Translation files (agent output) are JSON: {"po": <relative path>, "translations": {msgid: msgstr}}.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import polib

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "docs" / "locale" / "zh_CN" / "LC_MESSAGES"
GLOSSARY = ROOT / "docs" / "terms" / "glossary_orca7.csv"

# protected markup: things that must survive translation verbatim
PROTECT_PATTERNS = [
    r"\{(?:ref|doc|numref|term|cite|eq|download|figure|table)\}`[^`]*`",
    r"```[a-zA-Z0-9_\-]*",          # fence markers incl. language tags
    r"`[^`\n]+`",                    # inline code / roles
    r"\$[^$\n]+\$",                  # inline math
    r"\]\([^)\n]+\)",                # md link TARGET part only (link text is translatable)
    r"<https?://[^>\n]+>",
    r"https?://[A-Za-z0-9\-._~:/?#@!$&'()*+,;=%]+",
    r"\{[a-z_]+\}",                  # {guilabel} etc. leftovers
    r"%[A-Za-z][A-Za-z0-9_.]*",      # %scf blocks / keys
    r"![A-Z][A-Za-z0-9_]*",          # !B3LYP keywords
    r"\b[a-zA-Z]:[\\/][^\s\"`]*",    # windows-ish paths
    r"\b[\w\-]+\.(?:py|inp|xyz|gbw|hess|json|prop|dat|out|sh|bat|yaml|yml|cif|pdf|png|svg|smi)\b",
    r"\[\^[^\]]+\]",                 # footnote labels are identifiers, not prose
]


def stable_id(po_rel: str, msgctxt: str | None, msgid: str) -> str:
    """Deterministic short ID surviving line-number shifts across POT updates."""
    norm_po = str(po_rel).replace("\\", "/")
    ctx = msgctxt or ""
    return hashlib.sha1(f"{norm_po}\x00{ctx}\x00{msgid}".encode("utf-8")).hexdigest()[:12]


def _mask(text: str) -> tuple[str, list[str]]:
    """Blank protected spans; return (masked_text, tokens).

    In particular, a triple-backtick inline span is not three independent
    single-backtick spans, and Markdown punctuation is not part of a URL.
    """
    toks: list[str] = []
    remaining = list(text)

    def take(start: int, end: int, token: str | None = None) -> None:
        toks.append(text[start:end] if token is None else token)
        remaining[start:end] = " " * (end - start)

    fences = re.compile(r"(?m)^ {0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n[\s\S]*?^ {0,3}(?P=fence)[ \t]*$")
    for match in fences.finditer(text):
        take(match.start(), match.end())
    spans = re.compile(
        r"\{[A-Za-z][\w:-]*\}`[^`]*`"
        r"|(?P<ticks>`+)(?!`)(?P<content>.+?)(?<!`)(?P=ticks)(?!`)"
        r"|\$\$[\s\S]*?\$\$"
        r"|(?<!\\)\$(?!\$)[^$\n]+\$(?!\$)",
        re.S,
    )
    for match in spans.finditer("".join(remaining)):
        take(match.start(), match.end())

    # Balanced parentheses allow link targets such as article_(version).pdf.
    start = 0
    while True:
        plain = "".join(remaining)
        start = plain.find("](", start)
        if start < 0:
            break
        end, depth = start + 2, 1
        while end < len(text) and depth:
            if text[end] == "\\":
                end += 2
                continue
            depth += (text[end] == "(") - (text[end] == ")")
            end += 1
        if depth == 0:
            take(start, end)
        start = end

    urls = re.compile(r"<https?://[^>\n]+>|https?://[A-Za-z0-9\-._~:/?#@!$&'()*+,;=%]+")
    for match in urls.finditer("".join(remaining)):
        token = match.group().rstrip(".,;:!?，。；：")
        if not token.startswith("<"):
            token = token.rstrip("*")
            while token.endswith(")") and token.count(")") > token.count("("):
                token = token[:-1]
            token = token.rstrip(".,;:!?，。；：")
        take(match.start(), match.end(), token)

    plain = "".join(remaining)
    for pat in PROTECT_PATTERNS[7:]:
        for match in re.finditer(pat, plain):
            take(match.start(), match.end(), match.group().rstrip(".,;:，。；："))
    return "".join(remaining), toks


def protected_tokens(text: str) -> list[str]:
    """Collect non-overlapping markup; code may contain dollars or URLs."""
    return _mask(text)[1]


def mask_protected(text: str) -> str:
    """Text with all protected spans blanked (for numeric/term comparisons)."""
    return _mask(text)[0]


def token_multiset(text: str) -> dict[str, int]:
    """Count occurrences of each protected markup token in text."""
    ms: dict[str, int] = {}
    for t in protected_tokens(text):
        ms[t] = ms.get(t, 0) + 1
    return ms


def cjk_ratio(s: str) -> float:
    if not s:
        return 0.0
    n = sum(1 for ch in s if "CJK" in unicodedata.name(ch, ""))
    return n / len(s)


def latin_words(s: str) -> list[str]:
    return re.findall(r"[A-Za-z]{3,}", s)


def load_keep_english() -> set[str]:
    """English surfaces that must stay in English (orcaname kind + ORCA keywords)."""
    keep: set[str] = set()
    if GLOSSARY.exists():
        with GLOSSARY.open(encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                if r.get("kind") == "orcaname":
                    keep.add(r["en"].split("|")[0].strip().lower())
    keep.update({"orca", "python", "json", "yaml", "docker", "linux", "windows", "macos"})
    return keep


def load_glossary_terms() -> list[tuple[str, str, int]]:
    """(en, zh, freq) for multiword concepts, longest first."""
    out: list[tuple[str, str, int]] = []
    if GLOSSARY.exists():
        with GLOSSARY.open(encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                en = r["en"].split("|")[0].strip()
                zh_raw = (r.get("clean_zh") or r.get("zh") or "").strip()
                zh = zh_raw.split("（")[0].strip()
                freq_raw = r.get("freq")
                if freq_raw is not None and freq_raw != "":
                    try:
                        freq = int(freq_raw)
                    except ValueError:
                        freq = 0
                else:
                    freq = 10
                if " " in en and freq >= 10 and r.get("kind") == "concept" and zh:
                    out.append((en.lower(), zh, freq))
    out.sort(key=lambda x: -len(x[0]))
    return out


GLOSSARY_TERMS: list[tuple[str, str, int]] | None = None


def glossary_terms() -> list[tuple[str, str, int]]:
    global GLOSSARY_TERMS
    if GLOSSARY_TERMS is None:
        GLOSSARY_TERMS = load_glossary_terms()
    return GLOSSARY_TERMS


# --------------------------------------------------------------------------
def cmd_stats(_args: argparse.Namespace) -> int:
    total = translated = 0
    rows = []
    for f in sorted(LOCALE.rglob("*.po")):
        p = polib.pofile(str(f))
        active = [entry for entry in p if not entry.obsolete]
        n_t = sum(entry.translated() for entry in active)
        total += len(active)
        translated += n_t
        rel = str(f.relative_to(LOCALE)).replace("\\", "/")
        rows.append((rel, len(active), n_t))
    for rel, n, t in rows:
        pct = f"{(100 * t) / n:5.1f}%" if n else "  n/a"
        if t:
            print(f"{pct}  {t:5d}/{n:<5d}  {rel}")
    print(f"\nTOTAL {translated}/{total} ({100 * translated / max(total, 1):.1f}%)")
    return 0


# --------------------------------------------------------------------------
def cmd_export_many(args: argparse.Namespace) -> int:
    """Export untranslated entries from multiple .po files into one work file."""
    work: dict = {"work": []}
    total = 0
    for po in args.po.split(","):
        po = po.strip().replace("\\", "/")
        p = polib.pofile(str(LOCALE / po))
        entries = [e for e in p.untranslated_entries()]
        work["work"].append({
            "po": po,
            "total_untranslated": len(entries),
            "entries": [{
                "i": k,
                "id": stable_id(po, e.msgctxt, e.msgid),
                "msgctxt": e.msgctxt or "",
                "msgid": e.msgid,
            } for k, e in enumerate(entries)],
        })
        total += len(entries)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(work, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"exported {total} entries from {len(work['work'])} files -> {out}")
    return 0


# --------------------------------------------------------------------------
def cmd_export(args: argparse.Namespace) -> int:
    po_rel = str(args.po).replace("\\", "/")
    po_path = LOCALE / po_rel
    p = polib.pofile(str(po_path))
    entries = [e for e in p.untranslated_entries()]
    sel = entries[args.start : args.start + args.count]
    work = {
        "po": po_rel,
        "start": args.start,
        "count": len(sel),
        "total_untranslated": len(entries),
        "entries": [{
            "i": args.start + k,
            "id": stable_id(po_rel, e.msgctxt, e.msgid),
            "msgctxt": e.msgctxt or "",
            "msgid": e.msgid,
        } for k, e in enumerate(sel)],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(work, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"exported {len(sel)}/{len(entries)} untranslated -> {out}")
    return 0


# --------------------------------------------------------------------------
def validate(
    msgid: str,
    msgstr: str,
    keep_en: set[str],
    allow_missing: tuple[str, ...] = (),
) -> list[str]:
    """Protected-markup and basic quality validation."""
    issues: list[str] = []
    if not msgstr.strip():
        return ["empty"]
    src_ms = token_multiset(msgid)
    dst_ms = token_multiset(msgstr)
    for tok, n in src_ms.items():
        if tok in allow_missing:
            continue
        if dst_ms.get(tok, 0) < n:
            issues.append(f"missing/escaped token: {tok[:60]}")
    for tok, n in dst_ms.items():
        if src_ms.get(tok, 0) < n:
            issues.append(f"introduced token: {tok[:60]}")

    has_cjk = any("CJK" in unicodedata.name(ch, "") for ch in msgstr)
    if not has_cjk:
        words = latin_words(mask_protected(msgstr))
        keepish = {w.lower() for w in words} & keep_en
        if len(words) - len(keepish) >= 6 and cjk_ratio(msgid) == 0:
            issues.append("no CJK: looks untranslated")

    low_id = msgid.lower()
    for en, zh, _f in glossary_terms():
        if en in low_id:
            if zh and zh not in msgstr:
                issues.append(f"glossary: '{en}' -> expected '{zh}' in translation")
            break
    return issues


def cmd_import(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.trans).read_text(encoding="utf-8"))
    if "work" in data or "files" in data:
        files = data.get("work") or data.get("files")
        rc = 0
        for f in files:
            rc = _import_one(f["po"], f["translations"], args.report) or rc
        return rc
    po_rel = data.get("po") or args.po
    return _import_one(po_rel, data["translations"], args.report)


_AMBIGUOUS = object()


def _import_one(po_rel: str, trans, report_path: str) -> int:
    po_rel = str(po_rel).replace("\\", "/")
    po_path = LOCALE / po_rel
    p = polib.pofile(str(po_path))
    keep_en = load_keep_english()

    def _norm(t):
        if isinstance(t, str):
            return {"msgctxt": None, "msgid": t, "msgstr": "", "force": False,
                    "expect": None, "allow_missing": ()}
        if isinstance(t, tuple):
            k, v = t
            return {"msgctxt": None, "msgid": k, "msgstr": v, "force": False,
                    "expect": None, "allow_missing": ()}
        return {"msgctxt": t.get("msgctxt") or None,
                "msgid": t["msgid"],
                "msgstr": t.get("msgstr", t.get("translation", "")),
                "force": bool(t.get("force")),
                "expect": t.get("expect"),
                "allow_missing": tuple(t.get("allow_missing_tokens") or ())}

    if isinstance(trans, dict) and "entries" in trans:
        items = [_norm(t) for t in trans["entries"]]
    elif isinstance(trans, dict):
        items = [_norm(t) for t in trans.items()]
    else:
        items = [_norm(t) for t in trans]

    by_key: dict[tuple[str, str], list[polib.POEntry]] = {}
    by_msgid: dict[str, list[polib.POEntry]] = {}
    for e in p:
        if e.obsolete:
            continue
        by_key.setdefault((e.msgctxt or "", e.msgid), []).append(e)
        by_msgid.setdefault(e.msgid, []).append(e)

    def resolve(msgctxt, msgid):
        if msgctxt is not None:
            pool = by_key.get((msgctxt, msgid), [])
        else:
            pool = by_msgid.get(msgid, [])
            if len(pool) > 1 and not all(e.msgctxt in (None, "") for e in pool):
                return _AMBIGUOUS
        if not pool:
            return None
        return next((e for e in pool if not (e.msgstr.strip() and not e.fuzzy)), pool[0])

    applied = skipped_missing = skipped_notempty = rejected = 0
    report = []
    for item in items:
        msgctxt, msgid = item["msgctxt"], item["msgid"]
        msgstr, force, expect = item["msgstr"], item["force"], item["expect"]
        entry = resolve(msgctxt, msgid)
        if entry is _AMBIGUOUS:
            skipped_missing += 1
            report.append({
                "po": po_rel,
                "msgid": msgid,
                "issue": "ambiguous: msgid exists under several msgctxt values; retry with explicit msgctxt entries",
            })
            continue
        if entry is None:
            skipped_missing += 1
            report.append({
                "po": po_rel,
                "msgid": msgid,
                "issue": "msgid not found in po" + (" (msgctxt mismatch)" if msgctxt else ""),
            })
            continue
        if force and expect is not None and entry.msgstr != expect:
            rejected += 1
            report.append({
                "po": po_rel,
                "id": stable_id(po_rel, entry.msgctxt, msgid),
                "msgid": msgid,
                "msgstr": msgstr,
                "issue": "stale force: current translation differs from expected",
            })
            continue
        if entry.msgstr.strip() and not entry.fuzzy and not force:
            skipped_notempty += 1
            continue
        if force and entry.msgstr.strip() and entry.msgstr == msgstr:
            skipped_notempty += 1
            continue

        issues = validate(msgid, msgstr, keep_en, allow_missing=item["allow_missing"])
        if issues and any(("missing/escaped" in i or "introduced token" in i or i == "empty") for i in issues):
            rejected += 1
            report.append({
                "po": po_rel,
                "id": stable_id(po_rel, entry.msgctxt, msgid),
                "msgid": msgid,
                "msgstr": msgstr,
                "issue": issues,
            })
            continue

        entry.msgstr = msgstr
        if entry.fuzzy:
            entry.fuzzy = False
        if issues:
            report.append({
                "po": po_rel,
                "id": stable_id(po_rel, entry.msgctxt, msgid),
                "msgid": msgid,
                "msgstr": msgstr,
                "issue": issues,
                "applied": True,
            })
        applied += 1

    p.save(str(po_path))
    print(
        f"{po_rel}: applied {applied}, not-found {skipped_missing}, "
        f"already-done {skipped_notempty}, rejected {rejected}, warnings {len(report)}"
    )
    if report_path:
        rp = Path(report_path)
        rp.parent.mkdir(parents=True, exist_ok=True)
        if rp.exists():
            try:
                old = json.loads(rp.read_text(encoding="utf-8"))
            except Exception:
                old = []
            report = old + report
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if not (skipped_missing or rejected) else 1


# --------------------------------------------------------------------------
def _find_sphinx_intl_cmd() -> list[str]:
    scripts_dir = Path(sys.executable).resolve().parent
    for name in ("sphinx-intl.exe", "sphinx-intl"):
        cand = scripts_dir / name
        if cand.exists():
            return [str(cand)]
    which_cmd = shutil.which("sphinx-intl")
    if which_cmd:
        return [which_cmd]
    return [sys.executable, "-m", "sphinx_intl"]


def cmd_compile(_args: argparse.Namespace) -> int:
    cmd = _find_sphinx_intl_cmd() + [
        "build",
        "--locale-dir",
        str(ROOT / "docs" / "locale"),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or "") + (("\n" + r.stderr) if r.stderr else "")
    print(out.strip()[-2000:])
    return r.returncode


def main() -> int:
    ap = argparse.ArgumentParser(description="ORCA 7.0 PO translation workflow CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats").set_defaults(func=cmd_stats)

    em = sub.add_parser("export_many")
    em.add_argument("--po", required=True, help="comma-separated po paths (relative to LC_MESSAGES)")
    em.add_argument("--out", required=True)
    em.set_defaults(func=cmd_export_many)

    e = sub.add_parser("export")
    e.add_argument("--po", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--start", type=int, default=0)
    e.add_argument("--count", type=int, default=120)
    e.set_defaults(func=cmd_export)

    im = sub.add_parser("import")
    im.add_argument("--po", required=False, default="", help="default po path if JSON lacks 'po'")
    im.add_argument("--trans", required=True)
    im.add_argument("--report", default="")
    im.set_defaults(func=cmd_import)

    sub.add_parser("compile").set_defaults(func=cmd_compile)

    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
