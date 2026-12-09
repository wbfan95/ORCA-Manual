# -*- coding: utf-8 -*-
"""Migrate ORCA 6.1 zh_CN PO translations into ORCA 7.0 PO catalogs.

Rules applied in order (strictly preserving protected-markup token parity):
  Rule 1: Non-translatable verbatim copy (msgstr = msgid)
  Rule 2: Exact ORCA 6.1 match (normalized doc path first, then cross-doc)
          + deterministic canonicalization of 17 cross-file conflicts
          + ordinal superscript residue cleanup
  Rule 3: Deterministic whitespace/punctuation normalization, 6.1->7.0 version bumps,
          and ref/link target rename migration (asserting token_multiset parity)
  Rule 4: docs/terms/property_reference_zh.json exact matches inside property_file.po
  Rule 5: Export fuzzy TM candidates (similarity >= 0.80) to docs/locale/fuzzy_tm.jsonl

Outputs (on --apply):
  - Updated docs/locale/zh_CN/LC_MESSAGES/**/*.po
  - docs/locale/fuzzy_tm.jsonl
  - docs/_build/migration_report.json
"""

from __future__ import annotations

import argparse
import collections
import difflib
import json
import re
import sys
from pathlib import Path

import polib

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from po_workflow import stable_id, token_multiset

ROOT = Path(__file__).resolve().parent.parent
LOCALE_V7 = ROOT / "docs" / "locale" / "zh_CN" / "LC_MESSAGES"
DEFAULT_LOCALE_V6 = Path(r"D:\20260605 orca\docs\locale\zh_CN\LC_MESSAGES")
PROP_REF_JSON = ROOT / "docs" / "terms" / "property_reference_zh.json"
FUZZY_TM_PATH = ROOT / "docs" / "locale" / "fuzzy_tm.jsonl"
REPORT_PATH = ROOT / "docs" / "_build" / "migration_report.json"

ELEMENTS = {
    "H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne",
    "Na", "Mg", "Al", "Si", "P", "S", "Cl", "Ar", "K", "Ca",
    "Sc", "Ti", "V", "Cr", "Mn", "Fe", "Co", "Ni", "Cu", "Zn",
    "Ga", "Ge", "As", "Se", "Br", "Kr", "Rb", "Sr", "Y", "Zr",
    "Nb", "Mo", "Tc", "Ru", "Rh", "Pd", "Ag", "Cd", "In", "Sn",
    "Sb", "Te", "I", "Xe", "Cs", "Ba", "La", "Ce", "Pr", "Nd",
    "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er", "Tm", "Yb",
    "Lu", "Hf", "Ta", "W", "Re", "Os", "Ir", "Pt", "Au", "Hg",
    "Tl", "Pb", "Bi", "Po", "At", "Rn", "Fr", "Ra", "Ac", "Th",
    "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm",
    "Md", "No", "Lr", "Rf", "Db", "Sg", "Bh", "Hs", "Mt", "Ds",
    "Rg", "Cn", "Nh", "Fl", "Mc", "Lv", "Ts", "Og",
}

CANONICAL_HEADERS = {
    "Description": "说明",
    "Value": "取值",
    "Default": "默认值",
    "Boolean": "布尔值",
    "Block": "输入块",
}

TYPE_BOOL_FLAGS = {
    "D", "AD", "S", "I", "B", "YES", "NO", "Y", "N",
    "true", "false", "True", "False", "TRUE", "FALSE", "true/false",
    "X", "✓", "✗", "&check;",
}

PURE_UNITS = {
    "kcal/mol", "kJ/mol", "kJ mol$^{-1}$", "kcal mol$^{-1}$",
    "cm$^{-1}$", "cm⁻¹", "cm^-1", "a.m.u.", "a.u.", "eV", "meV",
    "Hartree", "Eh", "E_h", "Å", "Bohr", "GPa", "MPa", "bar", "kbar",
    "fs", "ps", "ns", "ms", "Debye", "debye", "K", "nm", "pm", "Hz", "MHz",
}

DOC_SEGMENT_MAP = {
    "essentialelements": "essentials",
    "workflowsautomatization": "workflowsautomation",
    "RI": "ri",
    "RPA": "rpa",
    "analyticDFT": "analyticdft",
    "energygradients_FCI": "fci",
    "index_essentialelements": "index_essentials",
    "index_workflowsautomatization": "index_workflowsautomation",
    "changes": "highlights",
}

TARGET_V7_TO_V6 = [
    ("essentials.", "essentialelements."),
    ("workflowsautomation.", "workflowsautomatization."),
    ("modelchemistries.fci", "modelchemistries.energygradients_FCI"),
    ("modelchemistries.analyticdft", "modelchemistries.analyticDFT"),
]

TARGET_V6_TO_V7 = [
    ("essentialelements.", "essentials."),
    ("workflowsautomatization.", "workflowsautomation."),
    ("modelchemistries.energygradients_FCI", "modelchemistries.fci"),
    ("modelchemistries.analyticDFT", "modelchemistries.analyticdft"),
]

RE_LATEX_CMD = re.compile(
    r"\\(?:frac|dfrac|tfrac|sum|prod|int|oint|begin|end|left|right|middle|mathbf|mathrm|mathit|"
    r"mathsf|mathtt|mathcal|mathfrak|mathscr|mathbb|boldsymbol|operatorname|mbox|text|textup|"
    r"textbf|textit|texttt|textsf|textsubscript|textsuperscript|hat|bar|tilde|vec|dot|ddot|"
    r"widehat|widetilde|overline|underline|stackrel|substack|binom|sqrt|partial|nabla|langle|"
    r"rangle|bra|ket|braket|vert|Vert|big|Big|bigg|Bigg|Bigl|Bigr|alpha|beta|gamma|delta|"
    r"epsilon|varepsilon|zeta|eta|theta|vartheta|iota|kappa|lambda|mu|nu|xi|pi|rho|varrho|"
    r"sigma|varsigma|tau|upsilon|phi|varphi|chi|psi|omega|Gamma|Delta|Theta|Lambda|Xi|Pi|"
    r"Sigma|Upsilon|Phi|Psi|Omega|cdot|cdots|vdots|ddots|times|otimes|oplus|approx|equiv|sim|"
    r"simeq|leq|geq|neq|to|gets|rightarrow|leftarrow|leftrightarrow|in|notin|propto|infty|"
    r"hbar|hslash|ell|Im|Re|dagger|ast|star|prime|bullet|circ|cup|cap|subset|supset|forall|"
    r"exists|neg|wedge|vee|arg|max|min|sup|inf|det|tr|Tr|diag|grad|div|curl|exp|ln|log|sin|"
    r"cos|tan|erf|erfc|underbrace|overbrace|limits|nolimits|hspace|vspace|quad|qquad|enspace|"
    r"thinspace|hfill|vfill|hline|cline|multicolumn)\b"
)


def normalize_doc_path(rel: str) -> str:
    rel = rel.replace("\\", "/")
    parts = rel.split("/")
    out = []
    for idx, part in enumerate(parts):
        if idx == len(parts) - 1 and part.endswith(".po"):
            stem = part[:-3]
            out.append(DOC_SEGMENT_MAP.get(stem, stem) + ".po")
        else:
            out.append(DOC_SEGMENT_MAP.get(part, part))
    return "/".join(out)


def _strip_rspan_cspan(s: str) -> tuple[bool, str]:
    m = re.match(r"^(?:\{(?:rspan|cspan)\}`\d+`\s*)+", s)
    if not m:
        return False, s
    return True, s[m.end():].strip()


def _is_pure_code_tokens(s: str) -> bool:
    if not s:
        return False
    # Fenced code block
    if re.fullmatch(r"\s*(`{3,}|~{3,})[^\n]*\n[\s\S]*?\1\s*", s):
        return True
    # Remove optional bold/italic wrappers around pure inline code
    inner = re.sub(r"^\*{1,2}(.*)\*{1,2}$", r"\1", s.strip())
    # Pure inline code spans separated only by punctuation/whitespace/conjunctions
    rem = re.sub(r"`[^`\n]+`", "", inner)
    rem = re.sub(r"\[\^[^\]]+\]", "", rem)  # optional footnote label
    if "`" in inner and re.fullmatch(r"[\s,;/|&+\-()*~.:]*", rem):
        return True
    return False


def _is_element_range(s: str) -> bool:
    clean = re.sub(r"^\*{1,2}(.*)\*{1,2}$", r"\1", s.strip())
    m = re.fullmatch(r"([A-Z][a-z]?)\s*-{1,2}\s*([A-Z][a-z]?)", clean)
    if m and m.group(1) in ELEMENTS and m.group(2) in ELEMENTS:
        return True
    return False


def _is_single_identifier(s: str) -> bool:
    if any(ch.isspace() for ch in s):
        return False
    if s.startswith(("!", "%")):
        return bool(re.fullmatch(r"[!%][A-Za-z0-9_.\-+*/()<>]+", s))
    if re.fullmatch(r"[A-Za-z0-9\-+*/().<>_]+", s):
        if "_" in s or "=" in s or "::" in s:
            return True
        if re.search(r"\.(?:py|inp|xyz|gbw|hess|json|prop|dat|out|sh|bat|yaml|yml|cif|pdf|png|svg|smi|cmp)\b", s):
            return True
        # Basis set / functional / mixed alphanumeric identifier (e.g. def2-TZVP, cc-pVTZ, 6-31G*)
        if any(ch.isdigit() for ch in s) and any(ch.isalpha() for ch in s) and "-" in s:
            return True
        if re.fullmatch(r"(?:cc|aug-cc|def2|dhf|ano|pc|ma|jun|jul|may|STO|Pople|GARC|PARC|adef2)-[A-Za-z0-9()\-+*,<>]+", s):
            return True
    return False


def _is_bare_latex_math(msgid: str) -> bool:
    s = msgid.strip()
    if not s:
        return False
    if s.startswith("$$") and s.endswith("$$"):
        return True
    has_math_syntax = bool(RE_LATEX_CMD.search(s)) or ("_{" in s or "^{" in s)
    if not has_math_syntax:
        return False
    # Exclude prose sentences containing inline math ($...$)
    if "$" in s:
        return False
    # Strip LaTeX commands & math syntax to ensure no multi-word English prose remains
    stripped = RE_LATEX_CMD.sub(" ", s)
    stripped = re.sub(r"\{[^{}]*\}", " ", stripped)
    words = re.findall(r"[A-Za-z]{4,}", stripped)
    # Bare equations may start with \n or contain <= 2 short identifier words
    if msgid.startswith("\n") or len(words) <= 2:
        return True
    return False


def is_non_translatable(msgid: str) -> bool:
    """Rule 1: Conservative detector for strictly verbatim non-translatable entries."""
    s = msgid.strip()
    if not s:
        return False

    # HTML tag-only entries (e.g. meili marker, <br>, <hr>)
    if re.fullmatch(r"(?:<[^>]+>\s*)+", s):
        return True

    # Type / boolean flags
    if s in TYPE_BOOL_FLAGS or s in PURE_UNITS:
        return True

    # Pure numbers / symbols / punctuation
    if re.fullmatch(r"[\d\s.,;:+\-*/=<>()\[\]{}%^_~|\\'\"!?@#$&°±×÷≈≠≤≥–—…·•/]+", s):
        return True

    # Pure inline code or fenced code block
    if _is_pure_code_tokens(s):
        return True

    # {rspan} / {cspan} code or Y/N table cells
    has_span, after_span = _strip_rspan_cspan(s)
    if has_span:
        if not after_span:
            return True
        if after_span in TYPE_BOOL_FLAGS or _is_pure_code_tokens(after_span):
            return True
        if re.fullmatch(r"[\d\s.,;:+\-*/=<>()\[\]{}%^_~|\\'\"!?@#$&°±×÷–—/]+", after_span):
            return True

    # Element ranges (e.g. H-Kr, Rb-Rn, **H-Kr**)
    if _is_element_range(s):
        return True

    # Pure inline math ($...$) with optional trailing punctuation
    if re.fullmatch(r"\$[^$\n]+\$[.,;:!?]?", s):
        return True

    # Pure role/ref/cite/numref/eq/doc or URL or markdown image
    if re.fullmatch(r"\{(?:ref|doc|numref|cite|eq|download)\}`[^`]+`[.,;:!?]?", s):
        return True
    if re.fullmatch(r"<https?://[^>\n]+>|https?://\S+", s):
        return True
    if re.fullmatch(r"!\[[^\]]*\]\([^)\n]+\)", s):
        return True

    # Single keyword / basis-set / filename identifier
    if _is_single_identifier(s):
        return True

    # Bare LaTeX display math blocks extracted without $$ delimiters
    if _is_bare_latex_math(msgid):
        return True

    return False


def clean_zh_residues(po_rel: str, msgid: str, zh: str) -> str:
    """Fix the 3 English ordinal superscript residues and canonicalize header conflicts."""
    if msgid in CANONICAL_HEADERS:
        return CANONICAL_HEADERS[msgid]
    if msgid == "With":
        if po_rel == "contents/workflowsautomation/compounddetails.po":
            return "With"
        return "其中"
    zh = zh.replace("0$^{th}$ 阶", "零阶")
    zh = zh.replace("1$^{st}$ 日", "1 日")
    zh = zh.replace("26$^{th}$ 日", "26 日")
    return zh


def _norm_ws_punct(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    s = re.sub(r"\s+", " ", s.strip())
    return s


def _to_v6_targets(s: str) -> str:
    out = s
    for v7, v6 in TARGET_V7_TO_V6:
        out = out.replace(v7, v6)
    out = re.sub(r"(?<=essentialelements\.)ri(?=[.\)`])", "RI", out)
    out = re.sub(r"(?<=modelchemistries\.)rpa(?=[.\)`])", "RPA", out)
    out = re.sub(r"(?<![A-Za-z])essentials(?=[/.`\)])", "essentialelements", out)
    out = re.sub(r"(?<![A-Za-z])workflowsautomation(?=[/.`\)])", "workflowsautomatization", out)
    return out


def _to_v7_targets(s: str) -> str:
    """Update ORCA 6 ref/link targets inside zh6 to ORCA 7 targets."""
    def _rewrite_target(target: str) -> str:
        t = target
        for v6, v7 in TARGET_V6_TO_V7:
            t = t.replace(v6, v7)
        t = re.sub(r"(?<=essentials\.)RI(?=[.\)`]|$)", "ri", t)
        t = re.sub(r"(?<=modelchemistries\.)RPA(?=[.\)`]|$)", "rpa", t)
        t = re.sub(r"(?<![A-Za-z])essentialelements(?=[/.]|$)", "essentials", t)
        t = re.sub(r"(?<![A-Za-z])workflowsautomatization(?=[/.]|$)", "workflowsautomation", t)
        return t

    # Rewrite inside Sphinx roles {ref}`...`, {doc}`...`, {numref}`...`, etc.
    out = re.sub(
        r"(\{(?:ref|doc|numref|term|cite|eq|download|figure|table)\}`)([^`]*)`",
        lambda m: f"{m.group(1)}{_rewrite_target(m.group(2))}`",
        s,
    )
    # Rewrite inside Markdown links ](target)
    out = re.sub(
        r"(\]\()([^)\n]+)(\))",
        lambda m: f"{m.group(1)}{_rewrite_target(m.group(2))}{m.group(3)}",
        out,
    )
    return out


def _char_ngrams(s: str, n: int = 5) -> set[str]:
    if len(s) < n:
        return {s}
    return {s[i : i + n] for i in range(len(s) - n + 1)}


class Orca6Index:
    """Indexed ORCA 6.1 translation corpus for exact, normalized, and fuzzy matching."""

    def __init__(self, locale_v6: Path) -> None:
        self.by_doc_key: dict[tuple[str, str, str], str] = {}
        self.by_doc_id: dict[tuple[str, str], list[str]] = collections.defaultdict(list)
        self.by_id_counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
        self.by_norm_doc: dict[tuple[str, str], list[tuple[str, str]]] = collections.defaultdict(list)
        self.by_norm_global: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
        self.doc_entries: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
        self.unique_entries: list[tuple[str, str]] = []
        self.ngram_index: dict[str, list[int]] = collections.defaultdict(list)

        seen_pairs: dict[str, str] = {}
        for po_path in sorted(locale_v6.rglob("*.po")):
            rel6 = str(po_path.relative_to(locale_v6)).replace("\\", "/")
            norm_doc = normalize_doc_path(rel6)
            po = polib.pofile(str(po_path))
            for e in po:
                if e.obsolete or not e.msgstr.strip() or e.fuzzy:
                    continue
                ctx = e.msgctxt or ""
                self.by_doc_key.setdefault((norm_doc, ctx, e.msgid), e.msgstr)
                self.by_doc_id[(norm_doc, e.msgid)].append(e.msgstr)
                self.by_id_counts[e.msgid][e.msgstr] += 1
                self.doc_entries[norm_doc].append((e.msgid, e.msgstr))
                norm_id = _norm_ws_punct(e.msgid)
                self.by_norm_doc[(norm_doc, norm_id)].append((e.msgid, e.msgstr))
                self.by_norm_global[norm_id].append((e.msgid, e.msgstr))
                seen_pairs.setdefault(e.msgid, e.msgstr)

        # Pick canonical most-common translation for fuzzy TM entries
        for msgid in sorted(seen_pairs):
            best_zh = self._best_global(msgid)
            if best_zh is not None:
                idx = len(self.unique_entries)
                self.unique_entries.append((msgid, best_zh))
                if len(msgid) >= 10:
                    for ng in _char_ngrams(_norm_ws_punct(msgid), 5):
                        self.ngram_index[ng].append(idx)

    def _best_global(self, msgid: str) -> str | None:
        counts = self.by_id_counts.get(msgid)
        if not counts:
            return None
        # Highest frequency first, tie-broken deterministically by string
        return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    def exact_match(self, norm_doc: str, msgctxt: str, msgid: str) -> tuple[str | None, str]:
        if (norm_doc, msgctxt, msgid) in self.by_doc_key:
            return self.by_doc_key[(norm_doc, msgctxt, msgid)], "same_doc_key"
        doc_list = self.by_doc_id.get((norm_doc, msgid))
        if doc_list:
            return doc_list[0], "same_doc_msgid"
        glob = self._best_global(msgid)
        if glob is not None:
            return glob, "cross_doc"
        return None, ""

    def best_fuzzy(self, norm_doc: str, en7: str, threshold: float = 0.80) -> tuple[str, str, float] | None:
        if len(en7.strip()) < 8:
            return None
        norm7 = _norm_ws_punct(en7)
        len7 = len(en7)
        best_ratio = 0.0
        best_pair: tuple[str, str] | None = None

        # 1. Check same normalized doc first
        for en6, zh6 in self.doc_entries.get(norm_doc, ()):
            if not (0.72 * len7 <= len(en6) <= 1.38 * len7):
                continue
            sm = difflib.SequenceMatcher(None, en7, en6)
            if sm.quick_ratio() < threshold:
                continue
            r = sm.ratio()
            if r > best_ratio:
                best_ratio = r
                best_pair = (en6, zh6)

        # 2. Global n-gram candidate search using rarest postings lists
        ngs = [ng for ng in _char_ngrams(norm7, 5) if ng in self.ngram_index]
        ngs.sort(key=lambda ng: len(self.ngram_index[ng]))
        cand_hits: collections.Counter[int] = collections.Counter()
        for ng in ngs[:16]:
            postings = self.ngram_index[ng]
            if len(postings) > 500:
                continue
            for idx in postings:
                cand_hits[idx] += 1

        for idx, _cnt in cand_hits.most_common(25):
            en6, zh6 = self.unique_entries[idx]
            if not (0.72 * len7 <= len(en6) <= 1.38 * len7):
                continue
            sm = difflib.SequenceMatcher(None, en7, en6)
            if sm.quick_ratio() < threshold:
                continue
            r = sm.ratio()
            if r > best_ratio:
                best_ratio = r
                best_pair = (en6, zh6)

        if best_pair and best_ratio >= threshold:
            return best_pair[0], best_pair[1], round(best_ratio, 4)
        return None


def migrate(orca6_locale: Path, apply: bool, reset: bool = False) -> dict:
    idx = Orca6Index(orca6_locale)
    prop_ref: dict[str, str] = {}
    if PROP_REF_JSON.exists():
        prop_ref = json.loads(PROP_REF_JSON.read_text(encoding="utf-8"))

    stats = {
        "files_total": 0,
        "files_modified": 0,
        "total_entries": 0,
        "already_translated": 0,
        "rule1_non_translatable": 0,
        "rule2_exact_same_doc": 0,
        "rule2_exact_cross_doc": 0,
        "rule3_ws_punct_norm": 0,
        "rule3_version_bump": 0,
        "rule3_ref_target_migration": 0,
        "rule4_property_ref": 0,
        "rule5_fuzzy_tm_exported": 0,
        "rejected_token_parity": 0,
        "untranslated_remaining": 0,
        "chars_total_en": 0,
        "chars_migrated_en": 0,
        "chars_remaining_en": 0,
    }
    rejected_details: list[dict] = []
    fuzzy_records: list[dict] = []
    version_mentions: list[dict] = []

    for po_path in sorted(LOCALE_V7.rglob("*.po")):
        stats["files_total"] += 1
        po_rel = str(po_path.relative_to(LOCALE_V7)).replace("\\", "/")
        norm_doc = normalize_doc_path(po_rel)
        po = polib.pofile(str(po_path))
        file_dirty = False

        for entry in po:
            if entry.obsolete:
                continue
            stats["total_entries"] += 1
            msgid = entry.msgid
            msgctxt = entry.msgctxt or ""
            stats["chars_total_en"] += len(msgid)

            if reset and (entry.msgstr or entry.fuzzy):
                entry.msgstr = ""
                entry.fuzzy = False
                file_dirty = True

            if entry.msgstr.strip() and not entry.fuzzy:
                stats["already_translated"] += 1
                stats["chars_migrated_en"] += len(msgid)
                continue

            if entry.fuzzy:
                entry.fuzzy = False
                file_dirty = True

            # Rule 1: Non-translatable verbatim copy
            if is_non_translatable(msgid):
                entry.msgstr = msgid
                stats["rule1_non_translatable"] += 1
                stats["chars_migrated_en"] += len(msgid)
                file_dirty = True
                continue

            # Rule 2: Exact ORCA 6.1 match
            zh_exact, match_kind = idx.exact_match(norm_doc, msgctxt, msgid)
            if zh_exact is not None:
                zh_clean = clean_zh_residues(po_rel, msgid, zh_exact)
                if token_multiset(msgid) == token_multiset(zh_clean):
                    entry.msgstr = zh_clean
                    if match_kind.startswith("same_doc"):
                        stats["rule2_exact_same_doc"] += 1
                    else:
                        stats["rule2_exact_cross_doc"] += 1
                    stats["chars_migrated_en"] += len(msgid)
                    file_dirty = True
                    if ("ORCA 6" in msgid or "6.1" in msgid) and len(version_mentions) < 50:
                        version_mentions.append({
                            "po": po_rel,
                            "id": stable_id(po_rel, msgctxt, msgid),
                            "msgid": msgid[:160],
                            "msgstr": zh_clean[:160],
                        })
                    continue
                else:
                    stats["rejected_token_parity"] += 1
                    rejected_details.append({
                        "po": po_rel,
                        "rule": "rule2",
                        "id": stable_id(po_rel, msgctxt, msgid),
                        "msgid": msgid[:160],
                    })
                    fuzzy_records.append({
                        "id": stable_id(po_rel, msgctxt, msgid),
                        "po": po_rel,
                        "msgctxt": msgctxt,
                        "en7": msgid,
                        "en6": msgid,
                        "zh6": zh_clean,
                        "ratio": 1.0,
                    })
                    stats["rule5_fuzzy_tm_exported"] += 1
                    stats["untranslated_remaining"] += 1
                    stats["chars_remaining_en"] += len(msgid)
                    continue

            # Rule 3a: Ref/link target rename migration
            cand_v6_target = _to_v6_targets(msgid)
            if cand_v6_target != msgid:
                zh6_target, _ = idx.exact_match(norm_doc, msgctxt, cand_v6_target)
                if zh6_target is not None:
                    zh7_target = _to_v7_targets(clean_zh_residues(po_rel, msgid, zh6_target))
                    if token_multiset(msgid) == token_multiset(zh7_target):
                        entry.msgstr = zh7_target
                        stats["rule3_ref_target_migration"] += 1
                        stats["chars_migrated_en"] += len(msgid)
                        file_dirty = True
                        continue
                    else:
                        stats["rejected_token_parity"] += 1
                        rejected_details.append({
                            "po": po_rel,
                            "rule": "rule3_ref_target",
                            "id": stable_id(po_rel, msgctxt, msgid),
                            "msgid": msgid[:160],
                        })
                        fuzzy_records.append({
                            "id": stable_id(po_rel, msgctxt, msgid),
                            "po": po_rel,
                            "msgctxt": msgctxt,
                            "en7": msgid,
                            "en6": cand_v6_target,
                            "zh6": zh6_target,
                            "ratio": round(difflib.SequenceMatcher(None, msgid, cand_v6_target).ratio(), 4),
                        })
                        stats["rule5_fuzzy_tm_exported"] += 1
                        stats["untranslated_remaining"] += 1
                        stats["chars_remaining_en"] += len(msgid)
                        continue

            # Rule 3b: Strict 6.1 -> 7.0 version bump match
            if "7.0" in msgid or "ORCA 7" in msgid:
                cand_v6_ver = msgid.replace("7.0", "6.1").replace("ORCA 7", "ORCA 6")
                if cand_v6_ver != msgid:
                    zh6_ver, _ = idx.exact_match(norm_doc, msgctxt, cand_v6_ver)
                    if zh6_ver is not None:
                        zh7_ver = zh6_ver.replace("6.1", "7.0").replace("ORCA 6", "ORCA 7")
                        if token_multiset(msgid) == token_multiset(zh7_ver):
                            entry.msgstr = zh7_ver
                            stats["rule3_version_bump"] += 1
                            stats["chars_migrated_en"] += len(msgid)
                            file_dirty = True
                            continue

            # Rule 3c: Whitespace / curly-quote / punctuation normalized match
            norm_id = _norm_ws_punct(msgid)
            norm_cands = idx.by_norm_doc.get((norm_doc, norm_id)) or idx.by_norm_global.get(norm_id)
            if norm_cands:
                en6_cand, zh6_cand = norm_cands[0]
                zh7_norm = clean_zh_residues(po_rel, msgid, zh6_cand)
                if re.sub(r"\s+", " ", msgid.strip()) == re.sub(r"\s+", " ", zh7_norm.strip()):
                    # Whitespace-only difference (e.g. trailing newline on math/code): keep msgid verbatim
                    entry.msgstr = msgid
                    stats["rule1_non_translatable"] += 1
                    stats["chars_migrated_en"] += len(msgid)
                    file_dirty = True
                    continue
                if token_multiset(msgid) == token_multiset(zh7_norm):
                    entry.msgstr = zh7_norm
                    stats["rule3_ws_punct_norm"] += 1
                    stats["chars_migrated_en"] += len(msgid)
                    file_dirty = True
                    continue
                else:
                    stats["rejected_token_parity"] += 1
                    rejected_details.append({
                        "po": po_rel,
                        "rule": "rule3_ws_norm",
                        "id": stable_id(po_rel, msgctxt, msgid),
                        "msgid": msgid[:160],
                    })

            # Rule 4: property_reference_zh.json exact matches inside property_file.po
            if po_rel == "contents/utilitiesvisualization/property_file.po" and msgid in prop_ref:
                zh_prop = prop_ref[msgid]
                if token_multiset(msgid) == token_multiset(zh_prop):
                    entry.msgstr = zh_prop
                    stats["rule4_property_ref"] += 1
                    stats["chars_migrated_en"] += len(msgid)
                    file_dirty = True
                    continue

            # Rule 5: Fuzzy TM candidate export (keep msgstr = "" in .po)
            stats["untranslated_remaining"] += 1
            stats["chars_remaining_en"] += len(msgid)
            fuzzy_hit = idx.best_fuzzy(norm_doc, msgid, threshold=0.80)
            if fuzzy_hit is not None:
                en6, zh6, ratio = fuzzy_hit
                fuzzy_records.append({
                    "id": stable_id(po_rel, msgctxt, msgid),
                    "po": po_rel,
                    "msgctxt": msgctxt,
                    "en7": msgid,
                    "en6": en6,
                    "zh6": zh6,
                    "ratio": ratio,
                })
                stats["rule5_fuzzy_tm_exported"] += 1

        if apply and file_dirty:
            po.save(str(po_path))
            stats["files_modified"] += 1

    # Post-check: verify 100% token_multiset parity on all populated entries if applied
    parity_failures = 0
    if apply:
        for po_path in sorted(LOCALE_V7.rglob("*.po")):
            for e in polib.pofile(str(po_path)):
                if not e.obsolete and e.msgstr.strip():
                    if token_multiset(e.msgid) != token_multiset(e.msgstr):
                        parity_failures += 1

        FUZZY_TM_PATH.parent.mkdir(parents=True, exist_ok=True)
        with FUZZY_TM_PATH.open("w", encoding="utf-8") as fh:
            for rec in fuzzy_records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

        report = {
            "apply": True,
            "orca6_locale": str(orca6_locale),
            "stats": stats,
            "parity_failures": parity_failures,
            "rejected_details": rejected_details,
            "orca6_version_mentions_sample": version_mentions,
        }
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        report = {
            "apply": False,
            "orca6_locale": str(orca6_locale),
            "stats": stats,
            "parity_failures": parity_failures,
            "rejected_details": rejected_details,
            "orca6_version_mentions_sample": version_mentions,
        }

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Migrate ORCA 6.1 zh_CN PO translations to ORCA 7.0")
    parser.add_argument("--orca6-locale", type=Path, default=DEFAULT_LOCALE_V6)
    parser.add_argument("--reset", action="store_true", help="Clear existing PO msgstr before applying migration")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Compute migration stats without writing files")
    mode.add_argument("--apply", action="store_true", help="Apply migration to .po files and export fuzzy TM + report")
    args = parser.parse_args()

    if not args.orca6_locale.exists():
        print(f"ERROR: ORCA 6.1 locale dir not found: {args.orca6_locale}", file=sys.stderr)
        return 2

    report = migrate(args.orca6_locale, apply=bool(args.apply), reset=bool(args.reset))
    print(json.dumps(report["stats"], ensure_ascii=False, indent=2))
    print(f"parity_failures={report['parity_failures']}, rejected={len(report['rejected_details'])}")
    return 1 if report["parity_failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
