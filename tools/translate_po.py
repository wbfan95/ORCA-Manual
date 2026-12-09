# -*- coding: utf-8 -*-
"""LLM translation CLI for remaining untranslated ORCA 7.0 zh_CN .po entries.

Supports Gemini Developer API with dynamic per-batch glossary injection from
docs/terms/glossary_llm.json, optional fuzzy TM hints from docs/locale/fuzzy_tm.jsonl,
and strict protected-markup token parity validation before saving .po files.
"""

from __future__ import annotations

import argparse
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

from po_workflow import stable_id, token_multiset

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "docs" / "locale" / "zh_CN" / "LC_MESSAGES"
GLOSSARY_LLM_PATH = ROOT / "docs" / "terms" / "glossary_llm.json"
FUZZY_TM_PATH = ROOT / "docs" / "locale" / "fuzzy_tm.jsonl"
ENV_PATH = ROOT / ".env"

SYSTEM_PROMPT = (
    "You are an expert computational chemist and technical translator translating the ORCA 7.0 "
    "manual from English into Simplified Chinese (zh_CN).\n"
    "Hard rules:\n"
    "1. Preserve ALL protected tokens verbatim character-for-character: inline code `...`, "
    "fenced code blocks ```...```, Sphinx roles {ref}`...`/{doc}`...`/{numref}`...`/{cite}`...`/{eq}`...`, "
    "inline/display math $...$/$$...$$, URLs, markdown link targets ](...), ORCA keywords (!B3LYP, %scf, etc.), "
    "numbers, and units.\n"
    "2. Follow the provided glossary strictly; use `notes` for context disambiguation "
    "(e.g., operator: 算符 in quantum mechanics vs 运算符 in programming/input syntax).\n"
    "3. Keep `kind=orcaname` program/module names in English (ORCA, SURFF, MOIST, GOAT, SHARK, etc.).\n"
    "4. Use Chinese full-width punctuation (，。：；（）“”——) in Chinese prose and insert a single "
    "half-width space between Chinese characters and Latin letters/digits.\n"
    "5. Do not add explanations or extra text. Return strictly JSON matching the schema."
)


def load_api_key_from_env() -> str | None:
    """Lightweight stdlib .env loader; never logs or prints the secret."""
    for env_name in ("GOOGLE_CLOUD_KEY", "GEMINI_API_KEY"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    if not ENV_PATH.exists():
        return None
    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        if k in ("GOOGLE_CLOUD_KEY", "GEMINI_API_KEY"):
            v = v.strip().strip('"').strip("'")
            if v:
                return v
    return None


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


def collect_untranslated(po_arg: str | None) -> list[tuple[Path, str, list[polib.POEntry]]]:
    if po_arg:
        rels = [p.strip().replace("\\", "/") for p in po_arg.split(",") if p.strip()]
        files = [LOCALE / rel for rel in rels]
    else:
        files = sorted(LOCALE.rglob("*.po"))

    work_files = []
    for path in files:
        if not path.exists():
            raise FileNotFoundError(f"PO file not found: {path}")
        rel = str(path.relative_to(LOCALE)).replace("\\", "/")
        po = polib.pofile(str(path))
        pending = [e for e in po if not e.obsolete and (not e.msgstr.strip() or e.fuzzy)]
        if pending:
            work_files.append((path, rel, pending))
    return work_files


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


def call_gemini(
    api_key: str,
    model: str,
    user_prompt: str,
    max_retries: int = 4,
) -> dict[str, str]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    body = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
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
        },
    }

    delay = 2.0
    for attempt in range(max_retries + 1):
        resp = requests.post(url, headers=headers, json=body, timeout=120)
        if resp.status_code == 200:
            data = resp.json()
            text = (
                data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
            )
            parsed = json.loads(text)
            return {item["id"]: item["msgstr"] for item in parsed.get("translations", [])}

        if resp.status_code == 402:
            raise RuntimeError(
                "Gemini API returned HTTP 402 (Payment Required / credits depleted). "
                "Top up billing or switch credentials in .env, then re-run translate_po.py to resume."
            )

        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_retries:
            retry_after = resp.headers.get("Retry-After")
            wait_s = float(retry_after) if retry_after and retry_after.isdigit() else delay
            time.sleep(min(wait_s, 60.0))
            delay *= 2.0
            continue

        # Never echo headers or API keys in error output
        err_snippet = (resp.text or "")[:300]
        raise RuntimeError(f"Gemini API failed with HTTP {resp.status_code}: {err_snippet}")

    raise RuntimeError("Gemini API request exhausted retries.")


def run(args: argparse.Namespace) -> int:
    work_files = collect_untranslated(args.po)
    glossary = load_glossary_llm()
    fuzzy_tm = load_fuzzy_tm() if args.use_fuzzy_tm else None

    batches: list[tuple[Path, str, list[dict]]] = []
    total_entries = 0
    total_chars = 0
    for po_path, po_rel, entries in work_files:
        items = []
        for e in entries:
            total_entries += 1
            total_chars += len(e.msgid)
            items.append({
                "id": stable_id(po_rel, e.msgctxt, e.msgid),
                "msgctxt": e.msgctxt or "",
                "msgid": e.msgid,
                "entry": e,
            })
        for i in range(0, len(items), args.batch_size):
            batches.append((po_path, po_rel, items[i : i + args.batch_size]))

    if args.max_batches is not None:
        batches = batches[: args.max_batches]

    est_input_tokens = 0
    tm_hit_entries = 0
    sys_tokens = estimate_tokens(SYSTEM_PROMPT)
    for _po_path, _po_rel, batch_items in batches:
        prompt, tm_hits = build_batch_payload(batch_items, glossary, fuzzy_tm)
        tm_hit_entries += tm_hits
        est_input_tokens += sys_tokens + estimate_tokens(prompt)

    est_output_tokens = math.ceil(sum(len(it["msgid"]) for _, _, b in batches for it in b) / 2.8)

    if args.dry_run:
        summary = {
            "backend": args.backend,
            "model": args.model,
            "use_fuzzy_tm": bool(args.use_fuzzy_tm),
            "files_with_untranslated": len(work_files),
            "untranslated_entries": total_entries,
            "untranslated_chars": total_chars,
            "batch_size": args.batch_size,
            "estimated_batches": len(batches),
            "fuzzy_tm_hits_in_batches": tm_hit_entries,
            "estimated_input_tokens": est_input_tokens,
            "estimated_output_tokens": est_output_tokens,
            "estimated_total_tokens": est_input_tokens + est_output_tokens,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    api_key = load_api_key_from_env()
    if not api_key:
        print(
            "ERROR: No GOOGLE_CLOUD_KEY or GEMINI_API_KEY found in environment or .env.",
            file=sys.stderr,
        )
        return 2

    applied = 0
    rejected_parity = 0
    missing_from_resp = 0

    # Group batches by file so we save each file cleanly after its batches succeed
    by_file: dict[Path, list[tuple[str, list[dict]]]] = {}
    for po_path, po_rel, batch_items in batches:
        by_file.setdefault(po_path, []).append((po_rel, batch_items))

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
                prompt, _ = build_batch_payload(batch_items, glossary, fuzzy_tm)
                trans_map = call_gemini(api_key, args.model, prompt)
                for it in batch_items:
                    eid = it["id"]
                    msgstr = trans_map.get(eid, "")
                    if not msgstr or not msgstr.strip():
                        missing_from_resp += 1
                        continue
                    if token_multiset(it["msgid"]) != token_multiset(msgstr):
                        rejected_parity += 1
                        print(f"[WARN] token_multiset mismatch in {po_rel} ({eid}); skipped.", file=sys.stderr)
                        continue
                    target_entry = entry_map.get(eid)
                    if target_entry is not None:
                        target_entry.msgstr = msgstr
                        target_entry.fuzzy = False
                        applied += 1
                        dirty = True
        finally:
            if dirty:
                po.save(str(po_path))

    print(
        json.dumps(
            {
                "applied": applied,
                "rejected_parity": rejected_parity,
                "missing_from_response": missing_from_resp,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Translate untranslated ORCA 7.0 .po entries via Gemini API")
    parser.add_argument("--backend", choices=["gemini"], default="gemini")
    parser.add_argument("--model", default="gemini-2.5-flash")
    parser.add_argument("--po", default=None, help="Single (or comma-separated) .po path relative to LC_MESSAGES")
    parser.add_argument("--batch-size", type=int, default=20)
    parser.add_argument("--max-batches", type=int, default=None)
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
