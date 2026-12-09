"""Incremental upstream crawler for the ORCA 7.0 HTML/Sphinx manual."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import sys
import tempfile
import threading
from typing import Any
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.upstream_config import (
    DEFAULT_BASE_URL,
    MANIFEST_PATH,
    PDF_ASSET_PATH,
    STATIC_ASSET_PATHS,
    UPSTREAM_DIR,
)

USER_AGENT = "ORCA7-Manual-Upstream-Sync/1.0 (+https://www.faccts.de/docs/orca/7.0/manual/)"
INDEX_FILES = ("searchindex.js", "sitemap.xml", "objects.inv")
EXTRA_HTML_FALLBACKS = ("genindex.html", "bibliography.html")
CHUNK_SIZE = 1024 * 256
IMAGE_PATH_RE = re.compile(
    r"(https?://[^\s\"'<>()]+/)?(?:\.\./)*(_images/[^\s\"'<>()\"',;?#\]}]+)"
)


class ContentValidationError(ValueError):
    """Raised when an upstream response fails content-type or body checks."""


@dataclass(frozen=True)
class FileRecord:
    """Metadata stored for each synced upstream file."""

    etag: str | None
    last_modified: str | None
    size: int
    sha256: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "etag": self.etag,
            "last_modified": self.last_modified,
            "size": self.size,
            "sha256": self.sha256,
        }


@dataclass(frozen=True)
class FetchResult:
    """Outcome of fetching a single relative path."""

    rel_path: str
    status: str  # "fetched" | "cached-304" | "failed"
    changed: bool
    record: FileRecord | None = None
    error: str | None = None


class SessionPool:
    """Thread-local pool of configured requests.Session objects."""

    def __init__(self, workers: int) -> None:
        self._workers = max(1, workers)
        self._local = threading.local()
        self._lock = threading.Lock()
        self._sessions: list[requests.Session] = []

    def get_session(self) -> requests.Session:
        session = getattr(self._local, "session", None)
        if session is not None:
            return session

        session = requests.Session()
        session.headers.update({"User-Agent": USER_AGENT})
        retry = Retry(
            total=4,
            connect=4,
            read=4,
            status=4,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET", "HEAD"}),
            respect_retry_after_header=True,
        )
        pool_size = max(4, self._workers)
        adapter = HTTPAdapter(
            pool_connections=pool_size,
            pool_maxsize=pool_size,
            max_retries=retry,
        )
        session.mount("https://", adapter)
        session.mount("http://", adapter)

        self._local.session = session
        with self._lock:
            self._sessions.append(session)
        return session

    def close(self) -> None:
        with self._lock:
            sessions = list(self._sessions)
            self._sessions.clear()
        for session in sessions:
            session.close()


def normalize_base_url(base_url: str) -> str:
    """Ensure base_url ends with a trailing slash."""
    cleaned = base_url.strip()
    if not cleaned.endswith("/"):
        cleaned += "/"
    return cleaned


def normalize_rel_path(raw_path: str) -> str:
    """Normalize a relative POSIX path and reject unsafe traversal."""
    if "\\" in raw_path or ":" in raw_path or "\x00" in raw_path:
        raise ValueError(f"Invalid characters in relative upstream path: {raw_path!r}")
    path_only = urlsplit(raw_path).path
    path_only = path_only.lstrip("/")
    norm = posixpath.normpath(path_only)
    if not norm or norm == "." or norm.startswith("../") or norm == "..":
        raise ValueError(f"Invalid relative upstream path: {raw_path!r}")
    return norm


def safe_dest_path(output_dir: Path, rel_path: str) -> Path:
    """Resolve a validated relative path inside output_dir without TOCTOU races."""
    norm_rel = normalize_rel_path(rel_path)
    root_resolved = Path(os.path.abspath(output_dir))
    dest = Path(os.path.normpath(os.path.join(root_resolved, *norm_rel.split("/"))))
    if dest != root_resolved and not dest.is_relative_to(root_resolved):
        raise ValueError(f"Path escapes output directory: {rel_path!r}")
    return dest


def compute_file_sha256(path: Path) -> str:
    """Compute hex SHA-256 of a local file."""
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            hasher.update(chunk)
    return hasher.hexdigest()


def atomic_write_bytes(dest: Path, data: bytes) -> None:
    """Write bytes atomically via a temporary file in the destination directory."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=dest.parent,
            prefix=".tmp_",
            suffix=dest.suffix or ".part",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            tmp_file.write(data)
            tmp_file.flush()
        os.replace(tmp_path, dest)
    except BaseException:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def atomic_write_json(dest: Path, payload: dict[str, Any]) -> None:
    """Serialize JSON deterministically and write atomically."""
    encoded = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    atomic_write_bytes(dest, encoded)


def load_json_dict(path: Path) -> dict[str, Any]:
    """Load a JSON object if the file exists and is valid, else return empty dict."""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[warn] Could not read {path}: {exc}", file=sys.stderr)
        return {}
    return data if isinstance(data, dict) else {}


def is_html_target(rel_path: str) -> bool:
    """Return True if the relative path is expected to be an HTML document."""
    return rel_path.lower().endswith((".html", ".htm"))


def validate_response_headers(rel_path: str, response: requests.Response) -> None:
    """Reject HTML Content-Type headers when fetching non-HTML targets."""
    if is_html_target(rel_path):
        return
    content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
    if content_type in {"text/html", "application/xhtml+xml"}:
        raise ContentValidationError(
            f"Rejected HTML Content-Type '{content_type}' for non-HTML target '{rel_path}'"
        )


def validate_body_prefix(rel_path: str, prefix_bytes: bytes) -> None:
    """Reject HTML soft-404 body prefixes when fetching non-HTML targets."""
    if is_html_target(rel_path):
        return
    prefix = (
        prefix_bytes[:512]
        .decode("utf-8", errors="ignore")
        .lstrip("\ufeff \t\r\n")
        .lower()
    )
    if prefix.startswith("<!doctype html") or prefix.startswith("<html"):
        raise ContentValidationError(
            f"Rejected HTML body prefix for non-HTML target '{rel_path}'"
        )


def build_conditional_headers(
    dest: Path,
    state_entry: dict[str, Any] | None,
    *,
    force: bool,
) -> tuple[dict[str, str], bool]:
    """Build conditional HTTP headers only when local file hash matches recorded state."""
    if force or not state_entry or not dest.is_file():
        return {}, False

    recorded_sha = state_entry.get("sha256")
    if not isinstance(recorded_sha, str) or not recorded_sha:
        return {}, False

    try:
        actual_sha = compute_file_sha256(dest)
    except OSError:
        return {}, False

    if actual_sha != recorded_sha:
        return {}, False

    headers: dict[str, str] = {}
    etag = state_entry.get("etag")
    last_modified = state_entry.get("last_modified")
    if isinstance(etag, str) and etag:
        headers["If-None-Match"] = etag
    if isinstance(last_modified, str) and last_modified:
        headers["If-Modified-Since"] = last_modified

    return headers, bool(headers)


def stream_validated_download(
    rel_path: str,
    response: requests.Response,
    dest: Path,
) -> tuple[int, str]:
    """Stream response body with validation into a temporary file and replace dest."""
    validate_response_headers(rel_path, response)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    hasher = hashlib.sha256()
    size = 0
    first_chunk_checked = False

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=dest.parent,
            prefix=".tmp_",
            suffix=dest.suffix or ".part",
            delete=False,
        ) as tmp_file:
            tmp_path = Path(tmp_file.name)
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                if not chunk:
                    continue
                if not first_chunk_checked:
                    validate_body_prefix(rel_path, chunk)
                    first_chunk_checked = True
                tmp_file.write(chunk)
                hasher.update(chunk)
                size += len(chunk)
            tmp_file.flush()

        if not first_chunk_checked:
            validate_body_prefix(rel_path, b"")

        os.replace(tmp_path, dest)
        return size, hasher.hexdigest()
    except BaseException:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def fetch_one(
    pool: SessionPool,
    base_url: str,
    output_dir: Path,
    rel_path: str,
    prev_state: dict[str, dict[str, Any]],
    *,
    timeout: float,
    force: bool,
) -> FetchResult:
    """Fetch one upstream resource with conditional requests, validation, and atomic write."""
    try:
        norm_rel = normalize_rel_path(rel_path)
        dest = safe_dest_path(output_dir, norm_rel)
    except ValueError as exc:
        return FetchResult(rel_path=rel_path, status="failed", changed=False, error=str(exc))

    url = urljoin(base_url, norm_rel)
    state_entry = prev_state.get(norm_rel)
    cond_headers, can_accept_304 = build_conditional_headers(dest, state_entry, force=force)
    session = pool.get_session()

    for attempt_unconditional in (False, True):
        req_headers = {} if attempt_unconditional else cond_headers
        try:
            with session.get(url, headers=req_headers, timeout=timeout, stream=True) as resp:
                if resp.status_code == 304 and not attempt_unconditional:
                    recorded_sha = state_entry.get("sha256") if state_entry else None
                    if (
                        can_accept_304
                        and dest.is_file()
                        and isinstance(recorded_sha, str)
                        and compute_file_sha256(dest) == recorded_sha
                    ):
                        size = dest.stat().st_size
                        record = FileRecord(
                            etag=resp.headers.get("ETag") or state_entry.get("etag"),
                            last_modified=(
                                resp.headers.get("Last-Modified")
                                or state_entry.get("last_modified")
                            ),
                            size=size,
                            sha256=recorded_sha,
                        )
                        return FetchResult(
                            rel_path=norm_rel,
                            status="cached-304",
                            changed=False,
                            record=record,
                        )
                    # Local file changed or missing; retry unconditionally.
                    continue

                resp.raise_for_status()
                if resp.status_code != 200:
                    raise requests.HTTPError(
                        f"Unexpected HTTP status {resp.status_code} for {norm_rel}",
                        response=resp,
                    )
                size, new_sha = stream_validated_download(norm_rel, resp, dest)
                prev_sha = state_entry.get("sha256") if state_entry else None
                record = FileRecord(
                    etag=resp.headers.get("ETag"),
                    last_modified=resp.headers.get("Last-Modified"),
                    size=size,
                    sha256=new_sha,
                )
                return FetchResult(
                    rel_path=norm_rel,
                    status="fetched",
                    changed=(prev_sha != new_sha),
                    record=record,
                )
        except (requests.RequestException, ContentValidationError, OSError) as exc:
            return FetchResult(
                rel_path=norm_rel,
                status="failed",
                changed=False,
                error=str(exc),
            )

    return FetchResult(
        rel_path=norm_rel,
        status="failed",
        changed=False,
        error="Unexpected conditional retry fallthrough",
    )


def fetch_batch(
    pool: SessionPool,
    base_url: str,
    output_dir: Path,
    rel_paths: list[str],
    prev_state: dict[str, dict[str, Any]],
    *,
    workers: int,
    timeout: float,
    force: bool,
) -> list[FetchResult]:
    """Fetch a list of relative paths concurrently."""
    unique_paths = sorted({normalize_rel_path(p) for p in rel_paths})
    if not unique_paths:
        return []

    results: list[FetchResult] = []
    max_workers = max(1, min(workers, len(unique_paths)))
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {
            executor.submit(
                fetch_one,
                pool,
                base_url,
                output_dir,
                rel_path,
                prev_state,
                timeout=timeout,
                force=force,
            ): rel_path
            for rel_path in unique_paths
        }
        for future in as_completed(future_map):
            results.append(future.result())

    results.sort(key=lambda item: item.rel_path)
    return results


def parse_searchindex(text: str) -> tuple[list[str], list[str]]:
    """Parse Sphinx Search.setIndex(...) JSON payload into (filenames, docnames)."""
    marker = "Search.setIndex("
    marker_idx = text.find(marker)
    if marker_idx == -1:
        raise ValueError("searchindex.js does not contain Search.setIndex(...)")

    obj_start = text.find("{", marker_idx + len(marker))
    obj_end = text.rfind("}")
    if obj_start == -1 or obj_end == -1 or obj_end <= obj_start:
        raise ValueError("Could not locate JSON object inside Search.setIndex(...)")

    payload = json.loads(text[obj_start : obj_end + 1])
    if not isinstance(payload, dict):
        raise ValueError("searchindex.js payload is not a JSON object")

    raw_filenames = payload.get("filenames")
    raw_docnames = payload.get("docnames")
    if not isinstance(raw_filenames, list) or not isinstance(raw_docnames, list):
        raise ValueError("searchindex.js missing 'filenames' or 'docnames' lists")

    filenames = [normalize_rel_path(str(item)) for item in raw_filenames]
    docnames = [normalize_rel_path(str(item)) for item in raw_docnames]
    return filenames, docnames


def parse_sitemap(xml_bytes: bytes, base_url: str) -> set[str]:
    """Extract non-404 relative URLs from sitemap.xml."""
    root = ET.fromstring(xml_bytes)
    base_parts = urlsplit(base_url)
    base_path = base_parts.path if base_parts.path.endswith("/") else f"{base_parts.path}/"
    discovered: set[str] = set()

    for elem in root.iter():
        tag = elem.tag.rsplit("}", 1)[-1]
        if tag != "loc" or not elem.text:
            continue
        loc = elem.text.strip()
        if not loc:
            continue

        loc_parts = urlsplit(loc)
        if loc_parts.scheme and loc_parts.netloc and loc_parts.netloc != base_parts.netloc:
            continue

        path = unquote(loc_parts.path)
        if base_path and path.startswith(base_path):
            rel = path[len(base_path) :]
        else:
            rel = path.lstrip("/")

        if not rel:
            rel = "index.html"
        elif rel.endswith("/"):
            rel = f"{rel}index.html"

        try:
            norm = normalize_rel_path(rel)
        except ValueError:
            continue

        if norm == "404.html" or norm.endswith("/404.html"):
            continue
        discovered.add(norm)

    return discovered


def resolve_image_candidate(
    raw_ref: str,
    html_rel_path: str,
    base_url: str,
) -> str | None:
    """Resolve an HTML attribute reference to a normalized _images/... path if applicable."""
    ref = raw_ref.strip()
    if not ref or ref.startswith(("#", "data:", "mailto:", "javascript:")):
        return None

    base_parts = urlsplit(base_url)
    base_path = base_parts.path if base_parts.path.endswith("/") else f"{base_parts.path}/"
    ref_parts = urlsplit(ref)

    if ref_parts.scheme or ref_parts.netloc:
        if ref_parts.netloc != base_parts.netloc:
            return None
        path = unquote(ref_parts.path)
        if path.startswith(base_path):
            path = path[len(base_path) :]
        else:
            return None
    else:
        path = unquote(ref_parts.path)
        if path.startswith("/"):
            if path.startswith(base_path):
                path = path[len(base_path) :]
            else:
                path = path.lstrip("/")
        else:
            html_dir = posixpath.dirname(html_rel_path)
            path = posixpath.normpath(posixpath.join(html_dir, path))

    while path.startswith("../"):
        path = path[3:]
    path = path.lstrip("./")

    if not path.startswith("_images/") or len(path) <= len("_images/"):
        return None

    try:
        return normalize_rel_path(path)
    except ValueError:
        return None


def extract_images_from_html(
    html_bytes: bytes,
    html_rel_path: str,
    base_url: str,
) -> set[str]:
    """Parse an HTML file with BeautifulSoup to discover all _images/... references."""
    soup = BeautifulSoup(html_bytes, "html.parser")
    candidates: list[str] = []

    for tag in soup.find_all("img"):
        src = tag.get("src")
        if isinstance(src, str):
            candidates.append(src)
        srcset = tag.get("srcset")
        if isinstance(srcset, str):
            candidates.extend(
                part.strip().split()[0] for part in srcset.split(",") if part.strip()
            )

    for tag in soup.find_all("a"):
        href = tag.get("href")
        if isinstance(href, str):
            candidates.append(href)

    for tag in soup.find_all("object"):
        data_attr = tag.get("data")
        if isinstance(data_attr, str):
            candidates.append(data_attr)

    for tag in soup.find_all("source"):
        srcset = tag.get("srcset")
        if isinstance(srcset, str):
            candidates.extend(
                part.strip().split()[0] for part in srcset.split(",") if part.strip()
            )

    found: set[str] = set()
    for candidate in candidates:
        resolved = resolve_image_candidate(candidate, html_rel_path, base_url)
        if resolved is not None:
            found.add(resolved)
    return found


def extract_images_from_markdown_source(source_text: str, base_url: str) -> set[str]:
    """Scan raw _sources/*.md.txt text for explicit _images/... references."""
    found: set[str] = set()
    for match in IMAGE_PATH_RE.finditer(source_text):
        prefix = match.group(1)
        if prefix and not prefix.startswith(base_url):
            continue
        rel_img = match.group(2)
        try:
            norm = normalize_rel_path(rel_img)
        except ValueError:
            continue
        if norm.startswith("_images/") and len(norm) > len("_images/"):
            found.add(norm)
    return found


def discover_all_images(
    output_dir: Path,
    html_rel_paths: list[str],
    source_rel_paths: list[str],
    base_url: str,
) -> list[str]:
    """Discover all referenced _images/... paths from fetched HTML and source files."""
    images: set[str] = set()

    for html_rel in html_rel_paths:
        html_file = safe_dest_path(output_dir, html_rel)
        if html_file.is_file():
            images.update(
                extract_images_from_html(html_file.read_bytes(), html_rel, base_url)
            )

    for src_rel in source_rel_paths:
        if not src_rel.endswith(".md.txt"):
            continue
        src_file = safe_dest_path(output_dir, src_rel)
        if src_file.is_file():
            text = src_file.read_text(encoding="utf-8", errors="replace")
            images.update(extract_images_from_markdown_source(text, base_url))

    return sorted(images)


def prune_stale_files(output_dir: Path, expected_rel_paths: set[str]) -> int:
    """Delete files inside output_dir not in expected_rel_paths (excluding fetch_state.json)."""
    if not output_dir.exists():
        return 0

    pruned = 0
    for path in sorted(output_dir.rglob("*"), reverse=True):
        if path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass
            continue

        rel = path.relative_to(output_dir).as_posix()
        if rel == "fetch_state.json":
            continue
        if rel not in expected_rel_paths:
            path.unlink()
            pruned += 1

    # Remove newly emptied parent directories after file deletion.
    for path in sorted(output_dir.rglob("*"), reverse=True):
        if path.is_dir():
            try:
                path.rmdir()
            except OSError:
                pass

    return pruned


def run_check_only(
    pool: SessionPool,
    base_url: str,
    output_dir: Path,
    manifest_path: Path,
    *,
    timeout: float,
    force: bool,
) -> int:
    """Check index files for upstream changes without writing local files.

    Exit codes: 0 if unchanged, 2 if changed, 1 on error.
    """
    fetch_state_path = output_dir / "fetch_state.json"
    fetch_state_raw = load_json_dict(fetch_state_path)
    state_files = fetch_state_raw.get("files", {})
    if not isinstance(state_files, dict):
        state_files = {}

    manifest_raw = load_json_dict(manifest_path)
    manifest_files = manifest_raw.get("files", {})
    if not isinstance(manifest_files, dict):
        manifest_files = {}

    session = pool.get_session()
    changed_files: list[str] = []

    for rel_path in INDEX_FILES:
        baseline = state_files.get(rel_path) or manifest_files.get(rel_path)
        headers: dict[str, str] = {}
        if not force and isinstance(baseline, dict):
            etag = baseline.get("etag")
            last_modified = baseline.get("last_modified")
            if isinstance(etag, str) and etag:
                headers["If-None-Match"] = etag
            if isinstance(last_modified, str) and last_modified:
                headers["If-Modified-Since"] = last_modified

        url = urljoin(base_url, rel_path)
        try:
            with session.get(url, headers=headers, timeout=timeout, stream=True) as resp:
                if resp.status_code == 304 and isinstance(baseline, dict):
                    print(f"[unchanged] {rel_path} (304 Not Modified)")
                    continue

                resp.raise_for_status()
                if resp.status_code != 200:
                    raise requests.HTTPError(
                        f"Unexpected HTTP status {resp.status_code} for {rel_path}",
                        response=resp,
                    )
                validate_response_headers(rel_path, resp)
                chunks: list[bytes] = []
                hasher = hashlib.sha256()
                first_checked = False
                for chunk in resp.iter_content(chunk_size=CHUNK_SIZE):
                    if not chunk:
                        continue
                    if not first_checked:
                        validate_body_prefix(rel_path, chunk)
                        first_checked = True
                    chunks.append(chunk)
                    hasher.update(chunk)

                if not first_checked:
                    validate_body_prefix(rel_path, b"")

                actual_sha = hasher.hexdigest()
                baseline_sha = baseline.get("sha256") if isinstance(baseline, dict) else None
                if baseline_sha and actual_sha == baseline_sha:
                    print(f"[unchanged] {rel_path} (sha256 matched)")
                else:
                    print(f"[changed]   {rel_path}")
                    changed_files.append(rel_path)
        except (requests.RequestException, ContentValidationError) as exc:
            print(f"[error]     {rel_path}: {exc}", file=sys.stderr)
            return 1

    if changed_files:
        print(f"Upstream check: {len(changed_files)} file(s) changed: {', '.join(changed_files)}")
        return 2

    print("Upstream check: all index files unchanged.")
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Incrementally fetch and mirror ORCA 7.0 upstream manual files."
    )
    parser.add_argument(
        "--base-url",
        default=DEFAULT_BASE_URL,
        help=f"Upstream manual base URL (default: {DEFAULT_BASE_URL})",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=UPSTREAM_DIR,
        help=f"Output upstream cache directory (default: {UPSTREAM_DIR})",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Concurrent download workers (default: 8)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP request timeout in seconds (default: 30)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Ignore conditional HTTP headers and re-download all files",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Check searchindex.js, sitemap.xml, objects.inv for changes (0=same, 2=changed, 1=error)",
    )
    parser.add_argument(
        "--include-pdf",
        action="store_true",
        help=f"Also fetch {PDF_ASSET_PATH} (skipped by default)",
    )
    parser.add_argument(
        "--no-manifest",
        action="store_true",
        help="Do not write upstream_manifest.json",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run incremental upstream synchronization or check-only probe."""
    args = parse_args(argv)
    base_url = normalize_base_url(args.base_url)
    output_dir = args.output
    workers = max(1, args.workers)
    pool = SessionPool(workers=workers)

    try:
        if args.check_only:
            return run_check_only(
                pool,
                base_url,
                output_dir,
                MANIFEST_PATH,
                timeout=args.timeout,
                force=args.force,
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        fetch_state_path = output_dir / "fetch_state.json"
        raw_state = load_json_dict(fetch_state_path)
        prev_files_raw = raw_state.get("files", {})
        prev_state: dict[str, dict[str, Any]] = (
            {k: v for k, v in prev_files_raw.items() if isinstance(v, dict)}
            if isinstance(prev_files_raw, dict)
            else {}
        )

        all_results: dict[str, FetchResult] = {}

        # Step 1: Fetch core index files.
        index_results = fetch_batch(
            pool,
            base_url,
            output_dir,
            list(INDEX_FILES),
            prev_state,
            workers=min(workers, len(INDEX_FILES)),
            timeout=args.timeout,
            force=args.force,
        )
        for res in index_results:
            all_results[res.rel_path] = res

        index_failures = [r for r in index_results if r.status == "failed"]
        if index_failures:
            for fail in index_failures:
                print(f"[error] Failed index file {fail.rel_path}: {fail.error}", file=sys.stderr)
            return 1

        searchindex_text = safe_dest_path(output_dir, "searchindex.js").read_text(
            encoding="utf-8", errors="replace"
        )
        filenames, docnames = parse_searchindex(searchindex_text)

        sitemap_bytes = safe_dest_path(output_dir, "sitemap.xml").read_bytes()
        sitemap_urls = parse_sitemap(sitemap_bytes, base_url)

        expected_doc_html = {f"{doc}.html" for doc in docnames}
        extra_sitemap_urls = sorted(sitemap_urls - expected_doc_html)
        for extra_url in extra_sitemap_urls:
            print(f"[info] Extra URL in sitemap.xml not in searchindex docnames: {extra_url}")

        # Step 3: Concurrently fetch _sources/<filename>.txt.
        source_targets = [f"_sources/{fn}.txt" for fn in filenames]
        source_results = fetch_batch(
            pool,
            base_url,
            output_dir,
            source_targets,
            prev_state,
            workers=workers,
            timeout=args.timeout,
            force=args.force,
        )
        for res in source_results:
            all_results[res.rel_path] = res

        # Step 4: Concurrently fetch <docname>.html (including genindex.html and bibliography.html).
        html_targets = set(expected_doc_html)
        for extra_html in EXTRA_HTML_FALLBACKS:
            if extra_html in sitemap_urls:
                html_targets.add(extra_html)

        html_results = fetch_batch(
            pool,
            base_url,
            output_dir,
            sorted(html_targets),
            prev_state,
            workers=workers,
            timeout=args.timeout,
            force=args.force,
        )
        for res in html_results:
            all_results[res.rel_path] = res

        # Step 5: Discover all _images/... references across fetched HTML and _sources/*.md.txt.
        discovered_images = discover_all_images(
            output_dir,
            sorted(html_targets),
            sorted(set(source_targets)),
            base_url,
        )

        # Step 6: Concurrently fetch discovered _images/* and static assets.
        asset_targets = list(discovered_images) + list(STATIC_ASSET_PATHS)
        if args.include_pdf:
            asset_targets.append(PDF_ASSET_PATH)

        asset_results = fetch_batch(
            pool,
            base_url,
            output_dir,
            asset_targets,
            prev_state,
            workers=workers,
            timeout=args.timeout,
            force=args.force,
        )
        for res in asset_results:
            all_results[res.rel_path] = res

        # Step 7: Prune stale files no longer in the discovered set.
        expected_all = set(all_results.keys())
        pruned_count = prune_stale_files(output_dir, expected_all)

        # Step 8: Persist fetch_state.json and deterministic upstream_manifest.json.
        new_files_state: dict[str, dict[str, Any]] = {}
        for rel_path in sorted(all_results.keys()):
            res = all_results[rel_path]
            if res.record is not None:
                new_files_state[rel_path] = res.record.to_dict()
            elif rel_path in prev_state and safe_dest_path(output_dir, rel_path).is_file():
                new_files_state[rel_path] = prev_state[rel_path]

        synced_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        atomic_write_json(
            fetch_state_path,
            {
                "base_url": base_url,
                "updated_at": synced_at,
                "files": new_files_state,
            },
        )

        if not args.no_manifest:
            manifest_payload = {
                "base_url": base_url,
                "synced_at": synced_at,
                "doc_count": len(docnames),
                "image_count": len(discovered_images),
                "files": new_files_state,
            }
            atomic_write_json(MANIFEST_PATH, manifest_payload)

        # Step 9: Print summary and exit non-zero if any required file failed.
        fetched_count = sum(1 for r in all_results.values() if r.status == "fetched")
        cached_count = sum(1 for r in all_results.values() if r.status == "cached-304")
        changed_count = sum(1 for r in all_results.values() if r.changed)
        failed_items = [r for r in all_results.values() if r.status == "failed"]

        for fail in failed_items:
            print(f"[failed] {fail.rel_path}: {fail.error}", file=sys.stderr)

        print(
            "Upstream sync summary: "
            f"total={len(all_results)}, "
            f"fetched={fetched_count}, "
            f"cached-304={cached_count}, "
            f"changed={changed_count}, "
            f"pruned={pruned_count}, "
            f"failed={len(failed_items)}"
        )
        return 1 if failed_items else 0
    finally:
        pool.close()


if __name__ == "__main__":
    raise SystemExit(main())
