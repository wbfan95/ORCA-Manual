"""Single-command end-to-end orchestration CLI for ORCA 7.0 manual sync and build."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import fetch_upstream
from tools.build_source import build_source
from tools.upstream_config import DOCS_BUILD_DIR, DOCS_SOURCE_DIR, ROOT


def _run_subprocess(cmd: list[str], label: str) -> int:
    """Run a subprocess with cwd=ROOT and stream output."""
    print(f"==> {label}: {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(ROOT), check=False)
    if proc.returncode != 0:
        print(f"[error] {label} exited with code {proc.returncode}", file=sys.stderr)
    return proc.returncode


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for sync_upstream."""
    parser = argparse.ArgumentParser(
        description="Sync upstream ORCA 7.0 manual, build docs/source/, and optionally run Sphinx & verification."
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip upstream network fetch and build purely from cached upstream/ files.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Check upstream index files for changes (delegates to fetch_upstream --check-only).",
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Run Sphinx HTML and gettext builds with warning logs.",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Run tools/verify_build.py after building.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Orchestrate upstream check/fetch, source generation, Sphinx builds, and verification."""
    args = parse_args(argv)

    if args.check_only:
        return fetch_upstream.main(["--check-only"])

    if not args.offline:
        rc = fetch_upstream.main([])
        if rc != 0:
            return rc

    report = build_source()
    print(
        f"Source build complete: {report['docs_converted']} docs, "
        f"{report['images']['resolved_doc_images']} doc images + "
        f"{report['images']['staged_raw_html_images']} raw HTML images, "
        f"{report['bibliography']['total_entries']} bib entries."
    )

    if args.build:
        DOCS_BUILD_DIR.mkdir(parents=True, exist_ok=True)
        html_warn = DOCS_BUILD_DIR / "warnings_html.txt"
        gettext_warn = DOCS_BUILD_DIR / "warnings_gettext.txt"

        rc = _run_subprocess(
            [
                sys.executable,
                "-m",
                "sphinx",
                "-b",
                "html",
                str(DOCS_SOURCE_DIR),
                str(DOCS_BUILD_DIR / "html"),
                "-w",
                str(html_warn),
            ],
            "Sphinx HTML build",
        )
        if rc != 0:
            return rc

        rc = _run_subprocess(
            [
                sys.executable,
                "-m",
                "sphinx",
                "-b",
                "gettext",
                str(DOCS_SOURCE_DIR),
                str(DOCS_BUILD_DIR / "gettext"),
                "-w",
                str(gettext_warn),
            ],
            "Sphinx gettext build",
        )
        if rc != 0:
            return rc

    if args.verify:
        verify_script = ROOT / "tools" / "verify_build.py"
        if not verify_script.is_file():
            print(
                f"[error] Verification script not found: {verify_script}",
                file=sys.stderr,
            )
            return 1
        rc = _run_subprocess([sys.executable, str(verify_script)], "Build verification")
        if rc != 0:
            return rc

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
