# -*- coding: utf-8 -*-
"""Non-mutating 1-request-per-model translation benchmark on a diverse 12-entry ORCA 7.0 sample.

Reads untranslated .po entries, docs/locale/fuzzy_tm.jsonl, and docs/terms/glossary_llm.json.
Never modifies any .po files and keeps live API calls minimal (1 call per candidate model, <= 4 total).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

import polib
import requests

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from po_workflow import mask_protected, stable_id, token_multiset
from translate_po import (
    LOCALE,
    ROOT,
    SYSTEM_PROMPT,
    build_batch_payload,
    build_batches,
    collect_untranslated,
    estimate_tokens,
    load_fuzzy_tm,
    load_glossary_llm,
    resolve_api_key,
)

OUTPUT_PATH = ROOT / "docs" / "_build" / "translation_benchmark.json"

SAMPLE_SPECS: list[tuple[str, str, str]] = [
    ("contents/preface/highlights.po", "a83a2c5bfc72", "orca7_prose_surff_highlight"),
    ("contents/preface/highlights.po", "fd6c22e81ad1", "orca7_prose_mdlink"),
    ("contents/modelchemistries/surff.po", "bb594e0804df", "orca7_prose_surff_cite"),
    ("contents/modelchemistries/surff.po", "56069f03e2ac", "orca7_code_percent_block"),
    ("contents/essentials/solvationmodels.po", "e285389f8984", "orca7_prose_moist_cite_ref"),
    ("contents/essentials/solvationmodels.po", "b02f20e45348", "table_desc_inline_math"),
    ("contents/essentials/solvationmodels.po", "283b916a6e59", "table_caption_short"),
    ("contents/essentials/solvationmodels.po", "14ec2f9db929", "orca7_gostshyp_bang_keyword"),
    ("contents/essentials/pressuremodels.po", "169cffea3b24", "orca7_gostshyp_math_ref_code"),
    ("contents/essentials/basisset.po", "5f43ef23a64c", "fuzzy_tm_numref_mdlink"),
    ("contents/essentials/basisset.po", "07543d760221", "fuzzy_tm_concept_code"),
    ("contents/essentials/solvationmodels.po", "7360595b9b26", "fuzzy_tm_bang_keyword"),
]

CANDIDATE_MODELS = [
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-flash-lite",
    "gemini-3-flash-preview",
]
FALLBACK_MODEL = "gemini-2.5-flash"
ORCA_KEEP_NAMES = ("SURFF", "MOIST", "GOSTSHYP", "ORCA")
_CJK_ASCII_GAP_RE = re.compile(r"[\u4e00-\u9fff][A-Za-z0-9]|[A-Za-z0-9][\u4e00-\u9fff]")


def load_benchmark_sample(fuzzy_tm: dict[str, dict]) -> list[dict]:
    by_po: dict[str, list[tuple[str, str]]] = {}
    for po_rel, eid, category in SAMPLE_SPECS:
        by_po.setdefault(po_rel, []).append((eid, category))

    resolved: dict[str, dict] = {}
    for po_rel, wanted in by_po.items():
        po_path = LOCALE / po_rel
        po = polib.pofile(str(po_path))
        entry_map = {
            stable_id(po_rel, e.msgctxt, e.msgid): e
            for e in po
            if not e.obsolete and (not e.msgstr.strip() or e.fuzzy)
        }
        for eid, category in wanted:
            entry = entry_map.get(eid)
            if entry is None:
                raise RuntimeError(f"Benchmark sample entry not found/untranslated: {po_rel} ({eid})")
            tm_rec = fuzzy_tm.get(eid)
            resolved[eid] = {
                "id": eid,
                "po": po_rel,
                "category": category,
                "msgctxt": entry.msgctxt or "",
                "msgid": entry.msgid,
                "fuzzy_hint": (
                    {
                        "orca6_en": tm_rec["en6"],
                        "orca6_zh": tm_rec["zh6"],
                        "similarity": tm_rec["ratio"],
                    }
                    if tm_rec
                    else None
                ),
            }

    return [resolved[eid] for _po, eid, _cat in SAMPLE_SPECS]


def call_gemini_benchmark(api_key: str, model: str, user_prompt: str) -> dict:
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

    t0 = time.perf_counter()
    try:
        resp = requests.post(url, headers=headers, json=body, timeout=180)
    except requests.RequestException as exc:
        return {
            "model": model,
            "http_status": None,
            "latency_s": round(time.perf_counter() - t0, 3),
            "error": f"RequestException: {type(exc).__name__}: {exc}",
            "usageMetadata": None,
            "translations": {},
        }
    latency_s = round(time.perf_counter() - t0, 3)

    if resp.status_code != 200:
        return {
            "model": model,
            "http_status": resp.status_code,
            "latency_s": latency_s,
            "error": (resp.text or "")[:400],
            "usageMetadata": None,
            "translations": {},
        }

    data = resp.json()
    cand = (data.get("candidates") or [{}])[0]
    text = (
        cand.get("content", {})
        .get("parts", [{}])[0]
        .get("text", "")
    )
    meta = data.get("usageMetadata") or {}
    usage = {
        "promptTokenCount": int(meta.get("promptTokenCount") or 0),
        "candidatesTokenCount": int(meta.get("candidatesTokenCount") or 0),
        "thoughtsTokenCount": int(meta.get("thoughtsTokenCount") or 0),
        "totalTokenCount": int(meta.get("totalTokenCount") or 0),
    }
    try:
        parsed = json.loads(text)
        trans_map = {item["id"]: item["msgstr"] for item in parsed.get("translations", [])}
        parse_err = None
    except Exception as exc:
        trans_map = {}
        parse_err = f"JSON parse error ({exc}); finishReason={cand.get('finishReason')}; raw={text[:200]}"
    return {
        "model": model,
        "http_status": 200,
        "latency_s": latency_s,
        "error": parse_err,
        "usageMetadata": usage,
        "translations": trans_map,
    }


def evaluate_model_result(raw: dict, sample_items: list[dict]) -> dict:
    if raw["http_status"] != 200:
        return {
            "model": raw["model"],
            "http_status": raw["http_status"],
            "latency_s": raw["latency_s"],
            "error": raw["error"],
            "usageMetadata": None,
            "metrics": None,
            "outputs": [],
        }

    trans_map = raw["translations"]
    token_pass = 0
    spacing_pass = 0
    spacing_total_violations = 0
    glossary_applicable = 0
    glossary_pass = 0
    outputs = []

    for it in sample_items:
        eid = it["id"]
        msgid = it["msgid"]
        msgstr = trans_map.get(eid, "")
        tok_ok = bool(msgstr.strip()) and (token_multiset(msgid) == token_multiset(msgstr))
        if tok_ok:
            token_pass += 1

        masked_zh = mask_protected(msgstr)
        gaps = _CJK_ASCII_GAP_RE.findall(masked_zh)
        spacing_ok = bool(msgstr.strip()) and (len(gaps) == 0)
        if spacing_ok:
            spacing_pass += 1
        spacing_total_violations += len(gaps)

        required_names = [name for name in ORCA_KEEP_NAMES if re.search(rf"\b{name}\b", msgid)]
        missing_names = [name for name in required_names if name not in msgstr]
        glossary_ok = len(missing_names) == 0
        if required_names:
            glossary_applicable += 1
            if glossary_ok:
                glossary_pass += 1

        outputs.append({
            "id": eid,
            "po": it["po"],
            "category": it["category"],
            "msgid": msgid,
            "fuzzy_hint": it["fuzzy_hint"],
            "msgstr": msgstr,
            "token_multiset_ok": tok_ok,
            "cjk_ascii_spacing_ok": spacing_ok,
            "cjk_ascii_spacing_violations": gaps,
            "required_orca_names": required_names,
            "missing_orca_names": missing_names,
            "glossary_ok": glossary_ok,
        })

    n = len(sample_items)
    return {
        "model": raw["model"],
        "http_status": raw["http_status"],
        "latency_s": raw["latency_s"],
        "error": raw["error"],
        "usageMetadata": raw["usageMetadata"],
        "metrics": {
            "token_multiset_pass": f"{token_pass} / {n}",
            "token_multiset_pass_count": token_pass,
            "cjk_ascii_spacing_pass": f"{spacing_pass} / {n}",
            "cjk_ascii_spacing_pass_count": spacing_pass,
            "cjk_ascii_spacing_violations_total": spacing_total_violations,
            "glossary_adherence_pass": f"{glossary_pass} / {glossary_applicable}",
            "glossary_adherence_pass_count": glossary_pass,
            "glossary_adherence_applicable": glossary_applicable,
        },
        "outputs": outputs,
    }


def compute_dry_run_budget(glossary: list[dict], fuzzy_tm: dict[str, dict]) -> dict:
    work_files = collect_untranslated(None)
    sys_tokens = estimate_tokens(SYSTEM_PROMPT)
    configs = {}
    for batch_size, max_chars in ((40, 6000), (60, 12000)):
        batches, total_entries, total_chars = build_batches(work_files, batch_size, max_chars)
        est_in = 0
        tm_hits_total = 0
        for _p, _rel, b_items in batches:
            prompt, tm_hits = build_batch_payload(b_items, glossary, fuzzy_tm)
            tm_hits_total += tm_hits
            est_in += sys_tokens + estimate_tokens(prompt)
        est_out = math.ceil(total_chars / 2.8)
        configs[f"{batch_size}/{max_chars}"] = {
            "batch_size": batch_size,
            "max_chars": max_chars,
            "files_with_untranslated": len(work_files),
            "untranslated_entries": total_entries,
            "untranslated_chars": total_chars,
            "estimated_batches": len(batches),
            "fuzzy_tm_hits_in_batches": tm_hits_total,
            "estimated_input_tokens": est_in,
            "estimated_output_tokens": est_out,
            "estimated_total_tokens": est_in + est_out,
            "days_at_500_rpd_flash_lite": math.ceil(len(batches) / 500),
            "days_at_20_rpd_flash": math.ceil(len(batches) / 20),
        }
    return configs


def extrapolate_model_budgets(
    model_results: list[dict],
    sample_items: list[dict],
    sample_est_in_tokens: int,
    dry_run_configs: dict,
) -> dict:
    sample_chars = sum(len(it["msgid"]) for it in sample_items)
    extrap: dict = {}
    for res in model_results:
        if res["http_status"] != 200 or not res["usageMetadata"]:
            continue
        usage = res["usageMetadata"]
        prompt_toks = usage["promptTokenCount"]
        out_toks = usage["candidatesTokenCount"]
        think_toks = usage["thoughtsTokenCount"]

        # Prompt overhead scales with dry-run estimated input tokens; output & thinking scale with source chars
        in_ratio = prompt_toks / max(sample_est_in_tokens, 1)
        out_per_char = out_toks / max(sample_chars, 1)
        think_per_char = think_toks / max(sample_chars, 1)

        per_cfg = {}
        for cfg_key, cfg in dry_run_configs.items():
            full_in = round(cfg["estimated_input_tokens"] * in_ratio)
            full_out = round(cfg["untranslated_chars"] * out_per_char)
            full_think = round(cfg["untranslated_chars"] * think_per_char)
            is_lite = "lite" in res["model"]
            rpd_limit = 500 if is_lite else 20
            per_cfg[cfg_key] = {
                "extrapolated_input_tokens": full_in,
                "extrapolated_output_tokens": full_out,
                "extrapolated_thinking_tokens": full_think,
                "extrapolated_total_tokens": full_in + full_out + full_think,
                "batches": cfg["estimated_batches"],
                "free_tier_rpd": rpd_limit,
                "days_needed_free_tier": math.ceil(cfg["estimated_batches"] / rpd_limit),
            }
        extrap[res["model"]] = {
            "prompt_calibration_vs_estimate": round(in_ratio, 4),
            "output_tokens_per_src_char": round(out_per_char, 4),
            "thinking_tokens_per_src_char": round(think_per_char, 4),
            "configs": per_cfg,
        }
    return extrap


def main() -> int:
    parser = argparse.ArgumentParser(description="1-request-per-model ORCA 7.0 translation benchmark")
    parser.add_argument("--out", type=Path, default=OUTPUT_PATH)
    args = parser.parse_args()

    api_key = resolve_api_key("gemini")
    glossary = load_glossary_llm()
    fuzzy_tm = load_fuzzy_tm()
    sample_items = load_benchmark_sample(fuzzy_tm)
    user_prompt, tm_hits = build_batch_payload(sample_items, glossary, fuzzy_tm)
    sample_est_in = estimate_tokens(SYSTEM_PROMPT) + estimate_tokens(user_prompt)

    dry_run_configs = compute_dry_run_budget(glossary, fuzzy_tm)

    models_to_try = list(CANDIDATE_MODELS)
    raw_results = []
    calls_made = 0
    used_fallback = False

    def _save_report() -> dict:
        evaluated = [evaluate_model_result(r, sample_items) for r in raw_results]
        extrapolated = extrapolate_model_budgets(evaluated, sample_items, sample_est_in, dry_run_configs)
        report = {
            "sample_count": len(sample_items),
            "sample_chars": sum(len(it["msgid"]) for it in sample_items),
            "sample_fuzzy_tm_hits": tm_hits,
            "sample_estimated_input_tokens": sample_est_in,
            "live_api_calls_made": calls_made,
            "models": evaluated,
            "full_manual_dry_run": dry_run_configs,
            "extrapolated_full_manual_budget": extrapolated,
        }
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report

    for model in models_to_try:
        if calls_made >= 4:
            break
        print(f"[benchmark] calling {model} ...", file=sys.stderr, flush=True)
        raw = call_gemini_benchmark(api_key, model, user_prompt)
        calls_made += 1
        raw_results.append(raw)
        print(
            f"[benchmark] {model} -> status={raw['http_status']} latency={raw['latency_s']}s"
            + (f" err={raw['error'][:120]}" if raw["error"] else ""),
            file=sys.stderr,
            flush=True,
        )
        report = _save_report()
        if (raw["http_status"] is None or raw["http_status"] in (400, 404, 429)) and not used_fallback and calls_made < 4:
            used_fallback = True
            print(f"[benchmark] calling fallback {FALLBACK_MODEL} ...", file=sys.stderr, flush=True)
            fb_raw = call_gemini_benchmark(api_key, FALLBACK_MODEL, user_prompt)
            calls_made += 1
            raw_results.append(fb_raw)
            print(
                f"[benchmark] {FALLBACK_MODEL} -> status={fb_raw['http_status']} latency={fb_raw['latency_s']}s"
                + (f" err={fb_raw['error'][:120]}" if fb_raw["error"] else ""),
                file=sys.stderr,
                flush=True,
            )
            report = _save_report()

    evaluated = report["models"]
    extrapolated = report["extrapolated_full_manual_budget"]

    # Compact stdout summary
    compact = {
        "saved_to": str(args.out),
        "live_api_calls_made": calls_made,
        "models": [
            {
                "model": m["model"],
                "http_status": m["http_status"],
                "latency_s": m["latency_s"],
                "usageMetadata": m["usageMetadata"],
                "metrics": m["metrics"],
                "error": m["error"],
            }
            for m in evaluated
        ],
        "extrapolated_full_manual_budget": extrapolated,
    }
    print(json.dumps(compact, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
