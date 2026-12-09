# -*- coding: utf-8 -*-
"""LLM and MT translation CLI for remaining untranslated ORCA 7.0 zh_CN .po entries.

Supports:
- Gemini Developer API (`--backend gemini`) with dynamic per-batch glossary injection
  from docs/terms/glossary_llm.json, optional fuzzy TM hints from docs/locale/fuzzy_tm.jsonl,
  optional thinking budget, and usageMetadata accounting.
- Google Cloud Translation API v2 (`--backend google-v2`) with HTML span protection for
  all `po_workflow._mask` tokens.
- Disjoint 4-group partitioning (`--group g1..g4`), prefix filtering (`--po-prefix`),
  JSONL logging of rejected/missing entries (`--rejected-out`), and strict
  protected-markup `token_multiset` parity validation before saving .po files.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import polib
import requests

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from po_workflow import PROTECT_PATTERNS, stable_id, token_multiset

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "docs" / "locale" / "zh_CN" / "LC_MESSAGES"
GLOSSARY_LLM_PATH = ROOT / "docs" / "terms" / "glossary_llm.json"
FUZZY_TM_PATH = ROOT / "docs" / "locale" / "fuzzy_tm.jsonl"
ENV_PATH = ROOT / ".env"
DEFAULT_GEMINI_MODEL = "gemini-3.1-flash-lite-preview"
RETRY_BACKOFF_SECONDS = (10.0, 20.0, 40.0, 60.0, 60.0, 60.0)

# Exact 4 disjoint groups covering 100% of all 148 .po files under LC_MESSAGES.
GROUP_SPECS: dict[str, tuple[str, ...]] = {
    "g1": (
        "index.po",
        "bibliography.po",
        "html_versions.po",
        "contents/preface/",
        "contents/quickstartguide/",
        "contents/essentials/",
    ),
    "g2": (
        "contents/modelchemistries/",
        "contents/moleculardynamics/",
        "contents/multiscalesimulations/",
    ),
    "g3": (
        "contents/spectroscopyproperties/",
        "contents/structurereactivity/",
    ),
    "g4": (
        "contents/utilitiesvisualization/",
        "contents/workflowsautomation/",
        "contents/orcaarchitecture/",
        "contents/appendix/",
    ),
}

SYSTEM_PROMPT = (
    "You are an expert computational chemist and technical translator translating the ORCA 7.0 "
    "manual from English into Simplified Chinese (zh_CN).\n"
    "Hard rules:\n"
    "1. Preserve ALL protected tokens verbatim character-for-character: inline code `...`, "
    "fenced code blocks ```...```, Sphinx roles {ref}`...`/{doc}`...`/{numref}`...`/{cite}`...`/{eq}`...`, "
    "inline/display math $...$/$$...$$, URLs, markdown link targets ](...), ORCA keywords (!B3LYP, %scf, etc.), "
    "numbers, and units. Never rewrite split math like 10$^{-12}$ into $10^{-12}$; keep $^{-12}$ verbatim.\n"
    "2. Follow the provided glossary strictly; use `notes` for context disambiguation "
    "(e.g., operator: 算符 in quantum mechanics vs 运算符 in programming/input syntax).\n"
    "3. Distinguish key domain terms accurately: `diabatic` = 透热态 (NOT 双原子); `impropers` = 非正常二面角 "
    "(NOT 非键项); `anti-Hermitian` = 反厄米; `bin-sort` = 分箱排序; `centroid` = 几何中心 (in geometry "
    "optimization); `spin-opposite-scaled` = 自旋相反分量标度.\n"
    "4. Keep `kind=orcaname` program/module names in English (ORCA, SURFF, MOIST, GOAT, SHARK, etc.).\n"
    "5. Preserve exact comparative/negation polarity (e.g., `harm less` = 误差更小, NOT 损害更大).\n"
    "6. Use Chinese full-width punctuation (，。：；（）“”——) in Chinese prose, insert a single "
    "half-width space between Chinese characters and Latin letters/digits, and NEVER insert spaces "
    "between two Chinese characters (write 标准泛函, not 标准 泛函), even if a Fuzzy TM hint has them.\n"
    "7. Do not add explanations or extra text. Return strictly JSON matching the schema."
)

_SPAN_PLACEHOLDER_RE = re.compile(
    r'<span\b[^>]*\bdata-k=["\']?(\d+)["\']?[^>]*>.*?</span>',
    flags=re.DOTALL | re.IGNORECASE,
)
_PRINTF_PLACEHOLDER_RE = re.compile(r"%\([A-Za-z0-9_]+\)[sdfr]|%[sd]")


def _matches_group_spec(rel: str, spec: str) -> bool:
    if spec.endswith("/"):
        return rel.startswith(spec)
    return rel == spec


def partition_all_po_files(locale_dir: Path = LOCALE) -> dict[str, list[str]]:
    """Partition all .po files into g1..g4 and assert 100% coverage with 0 overlap."""
    all_rels = sorted(str(p.relative_to(locale_dir)).replace("\\", "/") for p in locale_dir.rglob("*.po"))
    partitioned: dict[str, list[str]] = {g: [] for g in GROUP_SPECS}
    for rel in all_rels:
        matched_groups = [
            g for g, specs in GROUP_SPECS.items()
            if any(_matches_group_spec(rel, spec) for spec in specs)
        ]
        assert len(matched_groups) == 1, f"Group partition error for {rel}: matched={matched_groups}"
        partitioned[matched_groups[0]].append(rel)

    union_set = set()
    for g, files in partitioned.items():
        g_set = set(files)
        assert len(g_set) == len(files), f"Duplicate files in group {g}"
        assert not (union_set & g_set), f"Overlap detected in group {g}"
        union_set |= g_set

    assert len(union_set) == len(all_rels), (
        f"Group partition covers {len(union_set)} of {len(all_rels)} .po files"
    )
    if locale_dir == LOCALE and len(all_rels) == 148:
        assert len(union_set) == 148
    return partitioned


def load_api_key_from_env(env_names: tuple[str, ...] = ("GOOGLE_CLOUD_KEY", "GEMINI_API_KEY")) -> str | None:
    """Lightweight stdlib .env loader; never logs or prints the secret."""
    for env_name in env_names:
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    if not ENV_PATH.exists():
        return None
    env_map: dict[str, str] = {}
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        if k in env_names:
            v = v.strip().strip('"').strip("'")
            if v:
                env_map[k] = v
    for env_name in env_names:
        if env_name in env_map:
            return env_map[env_name]
    return None


def default_gemini_model() -> str:
    return load_api_key_from_env(("GEMINI_MODEL",)) or DEFAULT_GEMINI_MODEL


def resolve_api_key(backend: str, api_key_env: str | None = None) -> str:
    """Resolve and validate API key for the selected backend without exposing key values."""
    if backend == "google-v2":
        names = (api_key_env,) if api_key_env else ("GOOGLE_TRANSLATE_KEY",)
        key = load_api_key_from_env(names)
        if not key:
            raise RuntimeError(
                f"Missing {'/'.join(names)} in environment or .env. "
                "Cloud Translation v2 requires a standard GCP 'AIza...' API key saved as "
                "GOOGLE_TRANSLATE_KEY in .env (or specified via --api-key-env)."
            )
        if key.startswith("AQ."):
            raise RuntimeError(
                f"Key loaded from {'/'.join(names)} starts with 'AQ.', which is not accepted by "
                "Cloud Translation v2. Cloud Translation v2 requires a standard GCP 'AIza...' API key "
                "saved as GOOGLE_TRANSLATE_KEY in .env."
            )
        return key

    names = (api_key_env,) if api_key_env else ("GOOGLE_CLOUD_KEY", "GEMINI_API_KEY")
    key = load_api_key_from_env(names)
    if not key:
        raise RuntimeError(f"No {' or '.join(names)} found in environment or .env.")
    return key


def load_glossary_llm() -> list[dict]:
    if not GLOSSARY_LLM_PATH.exists():
        return []
    return json.loads(GLOSSARY_LLM_PATH.read_text(encoding="utf-8"))


def load_fuzzy_tm() -> dict[str, dict]:
    """Load fuzzy TM keyed by stable entry id (with fallback by en7)."""
    out: dict[str, dict] = {}
    if not FUZZY_TM_PATH.exists():
        return out
    with FUZZY_TM_PATH.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            if rec.get("id"):
                out[rec["id"]] = rec
    return out


def match_batch_glossary(batch_items: list[dict], glossary: list[dict], limit: int = 40) -> list[dict]:
    joined = "\n".join(item["msgid"] for item in batch_items)
    joined_low = joined.lower()
    matched = []
    for term in glossary:
        en = term.get("en", "").strip()
        if not en:
            continue
        en_primary = en.split("|")[0].strip()
        if not en_primary:
            continue
        if len(en_primary) <= 4 and en_primary.isalpha():
            if not re.search(rf"\b{re.escape(en_primary)}\b", joined):
                continue
        else:
            if en_primary.lower() not in joined_low:
                continue
        matched.append({
            "en": en_primary,
            "zh": term.get("clean_zh") or term.get("zh", ""),
            "notes": term.get("notes", ""),
            "kind": term.get("kind", ""),
        })
        if len(matched) >= limit:
            break
    return matched


def resolve_target_po_files(
    po_arg: str | None = None,
    po_prefix: str | None = None,
    group: str | None = None,
) -> list[Path]:
    """Resolve target .po files from --po, --po-prefix, --group, or all files."""
    selectors = [
        name for name, val in (("--po", po_arg), ("--po-prefix", po_prefix), ("--group", group)) if val
    ]
    if len(selectors) > 1:
        raise RuntimeError(f"Options {', '.join(selectors)} cannot be combined; specify at most one selector.")

    partitioned = partition_all_po_files(LOCALE)

    if po_arg:
        rels = [p.strip().replace("\\", "/") for p in po_arg.split(",") if p.strip()]
        files = [LOCALE / rel for rel in rels]
        for path in files:
            if not path.exists():
                raise FileNotFoundError(f"PO file not found: {path}")
        return files

    if group:
        return [LOCALE / rel for rel in partitioned[group]]

    if po_prefix:
        prefixes = [p.strip().replace("\\", "/").lstrip("./") for p in po_prefix.split(",") if p.strip()]
        all_rels = sorted(rel for files in partitioned.values() for rel in files)
        matched = [
            LOCALE / rel for rel in all_rels
            if any(rel == pref or rel.startswith(pref) for pref in prefixes)
        ]
        if not matched:
            raise FileNotFoundError(f"No .po files matched --po-prefix={po_prefix!r}")
        return matched

    return [LOCALE / rel for files in partitioned.values() for rel in files]


def collect_untranslated(
    po_arg: str | None,
    po_prefix: str | None = None,
    group: str | None = None,
) -> tuple[list[tuple[Path, str, list[polib.POEntry]]], int]:
    files = resolve_target_po_files(po_arg=po_arg, po_prefix=po_prefix, group=group)
    work_files = []
    for path in files:
        if not path.exists():
            raise FileNotFoundError(f"PO file not found: {path}")
        rel = str(path.relative_to(LOCALE)).replace("\\", "/")
        po = polib.pofile(str(path))
        pending = [e for e in po if not e.obsolete and (not e.msgstr.strip() or e.fuzzy)]
        if pending:
            work_files.append((path, rel, pending))
    return work_files, len(files)


def build_batches(
    work_files: list[tuple[Path, str, list[polib.POEntry]]],
    batch_size: int,
    max_chars: int,
) -> tuple[list[tuple[Path, str, list[dict]]], int, int]:
    """Group untranslated entries per file using both entry-count and char-budget limits."""
    batches: list[tuple[Path, str, list[dict]]] = []
    total_entries = 0
    total_chars = 0
    for po_path, po_rel, entries in work_files:
        batch: list[dict] = []
        batch_chars = 0
        for e in entries:
            total_entries += 1
            msg_len = len(e.msgid)
            total_chars += msg_len
            item = {
                "id": stable_id(po_rel, e.msgctxt, e.msgid),
                "msgctxt": e.msgctxt or "",
                "msgid": e.msgid,
                "entry": e,
            }
            if batch and (
                len(batch) >= batch_size
                or batch_chars >= max_chars
                or batch_chars + msg_len > max_chars
            ):
                batches.append((po_path, po_rel, batch))
                batch = []
                batch_chars = 0
            batch.append(item)
            batch_chars += msg_len
        if batch:
            batches.append((po_path, po_rel, batch))
    return batches, total_entries, total_chars


def estimate_tokens(text: str) -> int:
    # Conservative token estimate (~3.6 chars/token for mixed technical English/Markdown)
    return max(1, math.ceil(len(text) / 3.6))


def build_batch_payload(
    batch_items: list[dict],
    glossary: list[dict],
    fuzzy_tm: dict[str, dict] | None,
) -> tuple[str, int]:
    matched_terms = match_batch_glossary(batch_items, glossary)
    prompt_obj: dict = {
        "glossary": matched_terms,
        "entries": [
            {"id": it["id"], "msgctxt": it["msgctxt"], "msgid": it["msgid"]}
            for it in batch_items
        ],
    }
    tm_hits = 0
    if fuzzy_tm is not None:
        hints = []
        for it in batch_items:
            rec = fuzzy_tm.get(it["id"])
            if rec:
                tm_hits += 1
                hints.append({
                    "id": it["id"],
                    "orca6_en": rec["en6"],
                    "orca6_zh": rec["zh6"],
                    "similarity": rec["ratio"],
                })
        if hints:
            prompt_obj["fuzzy_tm_hints"] = hints

    user_prompt = (
        "Translate each entry's `msgid` into Simplified Chinese `msgstr`.\n"
        "Return a JSON object {\"translations\": [{\"id\": ..., \"msgstr\": ...}, ...]}.\n\n"
        + json.dumps(prompt_obj, ensure_ascii=False)
    )
    return user_prompt, tm_hits


def collect_protected_spans(text: str) -> list[tuple[int, int, str]]:
    """Find non-overlapping protected spans matching `po_workflow._mask` plus printf placeholders."""
    spans: list[tuple[int, int, str]] = []
    remaining = list(text)

    def take(start: int, end: int, token: str | None = None) -> None:
        tok = text[start:end] if token is None else token
        tok_end = start + len(tok) if token is not None else end
        if tok and tok_end > start:
            spans.append((start, tok_end, tok))
        remaining[start:end] = " " * (end - start)

    fences = re.compile(r"(?m)^ {0,3}(?P<fence>`{3,}|~{3,})[^\n]*\n[\s\S]*?^ {0,3}(?P=fence)[ \t]*$")
    for match in fences.finditer(text):
        take(match.start(), match.end())

    inline_spans = re.compile(
        r"\{[A-Za-z][\w:-]*\}`[^`]*`"
        r"|(?P<ticks>`+)(?!`)(?P<content>.+?)(?<!`)(?P=ticks)(?!`)"
        r"|\$\$[\s\S]*?\$\$"
        r"|(?<!\\)\$(?!\$)[^$\n]+\$(?!\$)",
        re.S,
    )
    for match in inline_spans.finditer("".join(remaining)):
        take(match.start(), match.end())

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
            token = match.group().rstrip(".,;:，。；：")
            take(match.start(), match.end(), token)

    for match in _PRINTF_PLACEHOLDER_RE.finditer("".join(remaining)):
        take(match.start(), match.end(), match.group())

    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    deduped: list[tuple[int, int, str]] = []
    last_end = 0
    for s, e, tok in spans:
        if s < last_end:
            continue
        deduped.append((s, e, tok))
        last_end = e
    return deduped


def mask_for_google_v2(text: str) -> tuple[str, list[str]]:
    """HTML-escape prose and wrap protected tokens in `<span class="notranslate" data-k="N">`."""
    spans = collect_protected_spans(text)
    tokens: list[str] = []
    parts: list[str] = []
    cursor = 0
    for idx, (start, end, tok) in enumerate(spans):
        if start > cursor:
            parts.append(html.escape(text[cursor:start], quote=False))
        tokens.append(tok)
        parts.append(f'<span class="notranslate" data-k="{idx}">{html.escape(tok, quote=False)}</span>')
        cursor = end
    if cursor < len(text):
        parts.append(html.escape(text[cursor:], quote=False))
    return "".join(parts), tokens


def unmask_from_google_v2(translated_html: str, tokens: list[str]) -> str:
    """Restore protected tokens verbatim while HTML-unescaping only surrounding prose."""
    out: list[str] = []
    cursor = 0
    for match in _SPAN_PLACEHOLDER_RE.finditer(translated_html):
        if match.start() > cursor:
            out.append(html.unescape(translated_html[cursor:match.start()]))
        idx = int(match.group(1))
        if 0 <= idx < len(tokens):
            out.append(tokens[idx])
        else:
            out.append(html.unescape(match.group(0)))
        cursor = match.end()
    if cursor < len(translated_html):
        out.append(html.unescape(translated_html[cursor:]))
    return "".join(out)


def _extract_usage(data: dict) -> dict[str, int]:
    meta = data.get("usageMetadata") or {}
    return {
        "promptTokenCount": int(meta.get("promptTokenCount") or 0),
        "candidatesTokenCount": int(meta.get("candidatesTokenCount") or 0),
        "thoughtsTokenCount": int(meta.get("thoughtsTokenCount") or 0),
        "totalTokenCount": int(meta.get("totalTokenCount") or 0),
    }


def _retry_wait_seconds(attempt: int, resp: requests.Response | None = None) -> float:
    base = RETRY_BACKOFF_SECONDS[min(attempt, len(RETRY_BACKOFF_SECONDS) - 1)]
    if resp is not None:
        retry_after = resp.headers.get("Retry-After")
        if retry_after:
            try:
                return min(max(float(retry_after), base), 120.0)
            except ValueError:
                pass
    return base


def call_gemini(
    api_key: str,
    model: str,
    user_prompt: str,
    max_retries: int = 6,
    thinking_budget: int | None = None,
) -> tuple[dict[str, str], dict[str, int]]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    gen_config: dict = {
        "temperature": 0.1,
        "responseMimeType": "application/json",
        "responseSchema": {
            "type": "OBJECT",
            "properties": {
                "translations": {
                    "type": "ARRAY",
                    "items": {
                        "type": "OBJECT",
                        "properties": {
                            "id": {"type": "STRING"},
                            "msgstr": {"type": "STRING"},
                        },
                        "required": ["id", "msgstr"],
                    },
                }
            },
            "required": ["translations"],
        },
    }
    if thinking_budget is not None:
        gen_config["thinkingConfig"] = {"thinkingBudget": thinking_budget}

    body = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": gen_config,
    }

    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(url, headers=headers, json=body, timeout=180)
        except requests.RequestException as exc:
            if attempt < max_retries:
                time.sleep(_retry_wait_seconds(attempt))
                continue
            raise RuntimeError(f"Gemini API network error after {max_retries + 1} attempts: {type(exc).__name__}") from exc

        if resp.status_code == 200:
            data = resp.json()
            text = (
                data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
            parsed = json.loads(text)
            trans_map = {item["id"]: item["msgstr"] for item in parsed.get("translations", [])}
            return trans_map, _extract_usage(data)

        if resp.status_code == 402:
            raise RuntimeError(
                "Gemini API returned HTTP 402 (Payment Required / credits depleted). "
                "Top up billing or switch credentials in .env, then re-run translate_po.py to resume."
            )

        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_retries:
            time.sleep(_retry_wait_seconds(attempt, resp))
            continue

        # Never echo headers or API keys in error output
        err_snippet = (resp.text or "")[:300]
        raise RuntimeError(f"Gemini API failed with HTTP {resp.status_code}: {err_snippet}")

    raise RuntimeError("Gemini API request exhausted retries.")


def call_google_v2(
    api_key: str,
    batch_items: list[dict],
    max_retries: int = 6,
) -> dict[str, str]:
    url = "https://translation.googleapis.com/language/translate/v2"
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": api_key,
    }
    masked_entries = [mask_for_google_v2(it["msgid"]) for it in batch_items]
    body = {
        "q": [html_q for html_q, _ in masked_entries],
        "source": "en",
        "target": "zh-CN",
        "format": "html",
    }

    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(url, headers=headers, json=body, timeout=120)
        except requests.RequestException as exc:
            if attempt < max_retries:
                time.sleep(_retry_wait_seconds(attempt))
                continue
            raise RuntimeError(
                f"Cloud Translation v2 network error after {max_retries + 1} attempts: {type(exc).__name__}"
            ) from exc

        if resp.status_code == 200:
            data = resp.json()
            rows = data.get("data", {}).get("translations", [])
            if len(rows) != len(batch_items):
                raise RuntimeError(
                    f"Cloud Translation v2 returned {len(rows)} items for {len(batch_items)} inputs."
                )
            out: dict[str, str] = {}
            for it, (_html_q, tokens), row in zip(batch_items, masked_entries, rows):
                out[it["id"]] = unmask_from_google_v2(row.get("translatedText", ""), tokens)
            return out

        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_retries:
            time.sleep(_retry_wait_seconds(attempt, resp))
            continue

        err_snippet = (resp.text or "")[:300]
        raise RuntimeError(f"Cloud Translation v2 failed with HTTP {resp.status_code}: {err_snippet}")

    raise RuntimeError("Cloud Translation v2 request exhausted retries.")


def _append_rejected_record(rejected_path: Path | None, record: dict) -> None:
    if rejected_path is None:
        return
    rejected_path.parent.mkdir(parents=True, exist_ok=True)
    with rejected_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def run(args: argparse.Namespace) -> int:
    if args.batch_size < 1 or args.max_chars < 1:
        raise RuntimeError("--batch-size and --max-chars must both be positive integers.")

    work_files, selected_po_files = collect_untranslated(
        args.po,
        po_prefix=args.po_prefix,
        group=args.group,
    )
    glossary = load_glossary_llm() if args.backend == "gemini" else []
    fuzzy_tm = load_fuzzy_tm() if (args.backend == "gemini" and args.use_fuzzy_tm) else None

    batches, total_entries, total_chars = build_batches(work_files, args.batch_size, args.max_chars)
    if args.max_batches is not None:
        batches = batches[: args.max_batches]

    selected_entries = sum(len(b) for _p, _rel, b in batches)
    est_input_tokens = 0
    tm_hit_entries = 0
    html_payload_chars = 0
    protected_span_count = 0

    if args.backend == "gemini":
        sys_tokens = estimate_tokens(SYSTEM_PROMPT)
        for _po_path, _po_rel, batch_items in batches:
            prompt, tm_hits = build_batch_payload(batch_items, glossary, fuzzy_tm)
            tm_hit_entries += tm_hits
            est_input_tokens += sys_tokens + estimate_tokens(prompt)
    else:
        for _po_path, _po_rel, batch_items in batches:
            for it in batch_items:
                html_q, toks = mask_for_google_v2(it["msgid"])
                html_payload_chars += len(html_q)
                protected_span_count += len(toks)
                est_input_tokens += estimate_tokens(html_q)

    est_output_tokens = math.ceil(sum(len(it["msgid"]) for _, _, b in batches for it in b) / 2.8)

    if args.dry_run:
        summary: dict = {
            "backend": args.backend,
            "model": args.model if args.backend == "gemini" else None,
            "group": args.group,
            "po_prefix": args.po_prefix,
            "use_fuzzy_tm": bool(args.use_fuzzy_tm) if args.backend == "gemini" else False,
            "selected_po_files": selected_po_files,
            "files_with_untranslated": len(work_files),
            "untranslated_entries": total_entries,
            "untranslated_chars": total_chars,
            "batch_size": args.batch_size,
            "max_chars": args.max_chars,
            "estimated_batches": len(batches),
            "fuzzy_tm_hits_in_batches": tm_hit_entries,
            "estimated_input_tokens": est_input_tokens,
            "estimated_output_tokens": est_output_tokens,
            "estimated_total_tokens": est_input_tokens + est_output_tokens,
        }
        if args.backend == "google-v2":
            summary["estimated_html_payload_chars"] = html_payload_chars
            summary["estimated_protected_spans"] = protected_span_count
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    api_key = resolve_api_key(args.backend, args.api_key_env)
    rejected_path = Path(args.rejected_out) if args.rejected_out else None

    applied = 0
    rejected_parity = 0
    missing_from_resp = 0
    requests_sent = 0
    processed_entries = 0
    total_batches = len(batches)
    usage_totals = {
        "promptTokenCount": 0,
        "candidatesTokenCount": 0,
        "thoughtsTokenCount": 0,
        "totalTokenCount": 0,
    }

    by_file: dict[Path, list[tuple[str, list[dict]]]] = {}
    for po_path, po_rel, batch_items in batches:
        by_file.setdefault(po_path, []).append((po_rel, batch_items))

    batch_idx = 0
    for po_path, file_batches in by_file.items():
        po = polib.pofile(str(po_path))
        entry_map = {
            stable_id(str(po_path.relative_to(LOCALE)).replace("\\", "/"), e.msgctxt, e.msgid): e
            for e in po
            if not e.obsolete
        }
        dirty = False
        try:
            for po_rel, batch_items in file_batches:
                batch_idx += 1
                if args.rpm_delay > 0 and requests_sent > 0:
                    time.sleep(args.rpm_delay)
                requests_sent += 1

                batch_tokens: int | str = "n/a"
                if args.backend == "gemini":
                    prompt, _ = build_batch_payload(batch_items, glossary, fuzzy_tm)
                    trans_map, usage = call_gemini(
                        api_key,
                        args.model,
                        prompt,
                        thinking_budget=args.thinking_budget,
                    )
                    batch_tokens = usage.get("totalTokenCount", 0)
                    for k in usage_totals:
                        usage_totals[k] += usage.get(k, 0)
                else:
                    trans_map = call_google_v2(api_key, batch_items)

                batch_applied = 0
                batch_rejected = 0
                for it in batch_items:
                    eid = it["id"]
                    msgstr = trans_map.get(eid, "")
                    if not msgstr or not msgstr.strip():
                        missing_from_resp += 1
                        batch_rejected += 1
                        _append_rejected_record(
                            rejected_path,
                            {
                                "id": eid,
                                "po": po_rel,
                                "msgctxt": it["msgctxt"],
                                "msgid": it["msgid"],
                                "raw_msgstr": msgstr,
                                "reason": "missing_from_response",
                            },
                        )
                        continue
                    if token_multiset(it["msgid"]) != token_multiset(msgstr):
                        rejected_parity += 1
                        batch_rejected += 1
                        print(f"[WARN] token_multiset mismatch in {po_rel} ({eid}); skipped.", file=sys.stderr)
                        _append_rejected_record(
                            rejected_path,
                            {
                                "id": eid,
                                "po": po_rel,
                                "msgctxt": it["msgctxt"],
                                "msgid": it["msgid"],
                                "raw_msgstr": msgstr,
                                "reason": "token_multiset_mismatch",
                            },
                        )
                        continue
                    target_entry = entry_map.get(eid)
                    if target_entry is not None:
                        target_entry.msgstr = msgstr
                        target_entry.fuzzy = False
                        applied += 1
                        batch_applied += 1
                        dirty = True

                processed_entries += len(batch_items)
                print(
                    f"[batch {batch_idx}/{total_batches}] {po_rel}: "
                    f"applied={batch_applied}, rejected={batch_rejected}, tokens={batch_tokens}",
                    flush=True,
                )
        except RuntimeError as exc:
            remaining_batches = max(0, total_batches - (batch_idx - 1))
            remaining_entries = max(0, selected_entries - processed_entries)
            raise RuntimeError(
                f"{exc} | Saved prior progress: applied={applied}, rejected={rejected_parity + missing_from_resp}, "
                f"remaining_batches={remaining_batches}, remaining_entries={remaining_entries}"
            ) from exc
        finally:
            if dirty:
                po.save(str(po_path))

    result = {
        "backend": args.backend,
        "model": args.model if args.backend == "gemini" else None,
        "group": args.group,
        "po_prefix": args.po_prefix,
        "requests_sent": requests_sent,
        "applied": applied,
        "rejected_parity": rejected_parity,
        "missing_from_response": missing_from_resp,
        "usage": usage_totals,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Translate untranslated ORCA 7.0 .po entries via Gemini or Google Translate v2")
    parser.add_argument("--backend", choices=["gemini", "google-v2"], default="gemini")
    parser.add_argument("--model", default=default_gemini_model())
    parser.add_argument("--api-key-env", default=None, help="Override environment variable name for API key lookup")
    parser.add_argument("--po", default=None, help="Single (or comma-separated) .po path relative to LC_MESSAGES")
    parser.add_argument("--po-prefix", default=None, help="Comma-separated relative directory/file prefixes under LC_MESSAGES")
    parser.add_argument("--group", choices=["g1", "g2", "g3", "g4"], default=None, help="Translate one of the 4 disjoint .po groups")
    parser.add_argument("--batch-size", type=int, default=40)
    parser.add_argument("--max-chars", type=int, default=6000)
    parser.add_argument("--max-batches", type=int, default=None)
    parser.add_argument("--rpm-delay", type=float, default=0.0, help="Seconds to sleep between API requests")
    parser.add_argument("--thinking-budget", type=int, default=None, help="Optional Gemini thinkingBudget")
    parser.add_argument("--rejected-out", default=None, help="JSONL path to append rejected/missing entries")
    parser.add_argument("--use-fuzzy-tm", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        return run(args)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
