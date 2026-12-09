"""Validate and export ORCA 7.0 glossary assets for Gemini API and Google Cloud Translation v3.

Reads ``docs/terms/glossary_orca7.csv`` (columns: ``kind,en,zh,clean_zh,notes,source``),
runs strict integrity checks, and exports:
  - ``docs/terms/glossary_llm.json``: rich JSON array for context-aware LLM (Gemini) prompts.
  - ``docs/terms/glossary_google_v3.csv``: headerless 2-column ``en,zh`` CSV for Google Cloud
    Translation v3, excluding ambiguous single words and enforcing do-not-translate identity pairs.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "docs" / "terms" / "glossary_orca7.csv"
DEFAULT_LLM_JSON = ROOT / "docs" / "terms" / "glossary_llm.json"
DEFAULT_GOOGLE_CSV = ROOT / "docs" / "terms" / "glossary_google_v3.csv"

REQUIRED_COLUMNS = ("kind", "en", "zh", "clean_zh", "notes", "source")

# Ambiguous single words or short 2-letter tokens excluded from Google Cloud Translation v3
# blind literal replacement (context-dependent terms remain handled in glossary_llm.json).
GOOGLE_V3_EXCLUDED_TERMS: set[str] = {
    # Explicitly ambiguous prose/technical words
    "operator",
    "angle",
    "reference",
    "structure",
    "mixing",
    "request",
    "plot",
    "format",
    "selection",
    "definition",
    "interaction",
    "transformation",
    "perturbation",
    "algorithm",
    "center",
    "shell",
    "moment",
    "scan",
    "bond",
    "charge",
    "charges",
    "root",
    "roots",
    "workers",
    "alpha",
    "beta",
    "sigma",
    "dressed",
    "exchange",
    "correlation",
    "minimum",
    "theory",
    "equations",
    "approximation",
    "region",
    "regions",
    "layer",
    "layers",
    "memory",
    "disk",
    "parallel",
    "installation",
    "density",
    "energy",
    "energies",
    "absorption",
    "excitations",
    "convergence",
    "iterations",
    "threshold",
    "fragment",
    "fragments",
    "simulation",
    "simulations",
    "temperature",
    "atom",
    "atoms",
    "electron",
    "electrons",
    "molecule",
    "molecules",
    "geometry",
    "orbital",
    "orbitals",
    "functional",
    "functionals",
    "gradient",
    "gradients",
    "coordinates",
    "constraints",
    "restraint",
    "amplitudes",
    "singles",
    "integrals",
    "configurations",
    "filename",
    "spin",
    "spectrum",
    "spectra",
    # Very short 2-letter abbreviations prone to false collisions in MT
    "AS",
    "CD",
    "FB",
    "IR",
    "MT",
    "OO",
    "PM",
    "PP",
    "pV",
}

# Critical do-not-translate identity pairs (en -> en) for Google Cloud Translation v3
GOOGLE_V3_IDENTITY_TERMS: tuple[str, ...] = (
    # Required core ORCA modules / keywords / methods
    "GOAT",
    "MOIST",
    "SHARK",
    "SURFF",
    "DOCKER",
    "DRACO",
    "GOSTSHYP",
    "OPI",
    "LEDAW",
    "SOLVATOR",
    "AutoCI",
    "NRoots",
    "CrystalPrep",
    "ROPT2",
    "CSF-ROPT2",
    "AutoDeltaSCF",
    "SLIC",
    "GARC",
    "BUPO",
    "HFLD",
    "ADFT",
    # Additional ORCA program/module/functional names that must stay verbatim
    "ORCA",
    "MDCI",
    "LibXC",
    "xtb",
    "orca_mapspc",
    "IROOT",
    "MOREAD",
    "JSON",
    "SmartSCF",
    "RITrafo",
    "cuEST",
    "r2SCAN",
    "Skala",
    "COS-BUPO/J",
    "DeltaSCF",
)


def load_and_validate_master(csv_path: Path) -> list[dict[str, str]]:
    """Load ``glossary_orca7.csv`` and enforce schema, uniqueness, and whitespace invariants."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"Master glossary not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or tuple(reader.fieldnames) != REQUIRED_COLUMNS:
            raise ValueError(
                f"Invalid CSV header in {csv_path}: expected {REQUIRED_COLUMNS}, got {reader.fieldnames}"
            )
        rows = list(reader)

    seen_en: set[str] = set()
    seen_en_lower: set[str] = set()
    errors: list[str] = []

    for idx, row in enumerate(rows, start=2):
        for col in REQUIRED_COLUMNS:
            val = row.get(col)
            if val is None:
                errors.append(f"Line {idx}: missing column {col!r}")
                continue
            if val != val.strip():
                errors.append(f"Line {idx} ({col}): leading/trailing whitespace in {val!r}")

        en = row["en"]
        zh = row["zh"]
        clean_zh = row["clean_zh"]

        if not en:
            errors.append(f"Line {idx}: empty 'en'")
        if not zh:
            errors.append(f"Line {idx} ({en!r}): empty 'zh'")
        if not clean_zh:
            errors.append(f"Line {idx} ({en!r}): empty 'clean_zh'")

        if en in seen_en:
            errors.append(f"Line {idx}: duplicate 'en' key {en!r}")
        elif en.lower() in seen_en_lower:
            errors.append(f"Line {idx}: case-insensitive duplicate 'en' key {en!r}")

        seen_en.add(en)
        seen_en_lower.add(en.lower())

        if any(ch in clean_zh for ch in ("（", "）", "(", ")")):
            errors.append(
                f"Line {idx} ({en!r}): parenthetical note found in clean_zh {clean_zh!r}"
            )

    missing_identities = [t for t in GOOGLE_V3_IDENTITY_TERMS if t not in seen_en]
    if missing_identities:
        errors.append(f"Identity terms missing from master glossary: {missing_identities}")

    if errors:
        raise ValueError("Master glossary validation failed:\n  " + "\n  ".join(errors))

    return rows


def export_llm_json(rows: list[dict[str, str]], out_path: Path) -> int:
    """Export rich glossary entries for Gemini API prompts."""
    payload = [
        {
            "en": r["en"],
            "zh": r["zh"],
            "clean_zh": r["clean_zh"],
            "notes": r["notes"],
            "kind": r["kind"],
            "source": r["source"],
        }
        for r in rows
    ]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return len(payload)


def export_google_v3_csv(rows: list[dict[str, str]], out_path: Path) -> tuple[int, int]:
    """Export strict headerless 2-column ``en,zh`` CSV for Google Cloud Translation v3.

    Returns ``(exported_count, excluded_count)``.
    """
    excluded_lower = {t.lower() for t in GOOGLE_V3_EXCLUDED_TERMS}
    identity_set = set(GOOGLE_V3_IDENTITY_TERMS)

    pairs: list[tuple[str, str]] = []
    seen_pairs: set[str] = set()
    excluded_count = 0

    for r in rows:
        en = r["en"]
        if en in identity_set:
            target = en
        elif en in GOOGLE_V3_EXCLUDED_TERMS or en.lower() in excluded_lower:
            excluded_count += 1
            continue
        else:
            target = r["clean_zh"]

        if en in seen_pairs:
            continue
        seen_pairs.add(en)
        pairs.append((en, target))

    # Guarantee every identity term is present even if ordering/filtering changes later
    for term in GOOGLE_V3_IDENTITY_TERMS:
        if term not in seen_pairs:
            pairs.append((term, term))
            seen_pairs.add(term)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerows(pairs)

    return len(pairs), excluded_count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Master glossary CSV")
    parser.add_argument("--llm-json", type=Path, default=DEFAULT_LLM_JSON, help="Output LLM JSON")
    parser.add_argument(
        "--google-csv", type=Path, default=DEFAULT_GOOGLE_CSV, help="Output Google v3 CSV"
    )
    args = parser.parse_args(argv)

    rows = load_and_validate_master(args.input)
    llm_count = export_llm_json(rows, args.llm_json)
    gv3_count, excluded_count = export_google_v3_csv(rows, args.google_csv)

    print(f"Validated master glossary: {args.input} ({len(rows)} terms)")
    print(f"Exported LLM JSON:         {args.llm_json} ({llm_count} terms)")
    print(
        f"Exported Google v3 CSV:    {args.google_csv} "
        f"({gv3_count} pairs, {excluded_count} ambiguous terms excluded, "
        f"{len(GOOGLE_V3_IDENTITY_TERMS)} identity pairs locked)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
