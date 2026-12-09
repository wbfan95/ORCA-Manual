# ORCA 7.0 Manual — Reproducible ReadTheDocs & i18n Pipeline

Reproducible Sphinx source mirror, verification suite, and localization-ready build pipeline for the **ORCA 7.0 Manual** (synced from `https://www.faccts.de/docs/orca/7.0/manual/`).

## Why ReadTheDocs / Sphinx + MyST + Furo + gettext (`sphinx-intl`)

- **Native parity with upstream ORCA 7.0 docs**: The upstream manual is built with Sphinx, MyST-Parser (`.md`), Furo, `sphinxcontrib-bibtex`, `sphinx-design`, `sphinx-subfigure`, `linuxdoc.rstFlatTable`, `sphinx-copybutton`, and MathJax. Rebuilding in the exact same stack preserves equations, subfigures, `flat-table` row/col spans, custom ORCA input lexers (`orca`, `orcainput`, `orcainputcompound`), and exact `[1]`–`[916]` citation numbering.
- **First-class localization (`gettext` + `sphinx-intl`)**: Sphinx extracts `148` `.pot` message catalogs (`26,799` translatable `msgid` entries) with `gettext_compact = False` and `locale_dirs = ["../locale"]`. Translated `.po` files plug directly into `docs/locale/<lang>/LC_MESSAGES/` and ReadTheDocs builds via the `READTHEDOCS_LANGUAGE` hook in `docs/source/conf.py`.
- **Single source for Web & PDF**: The same MyST source tree targets ReadTheDocs HTML (`furo`) and future XeLaTeX PDF builds (`latex_engine = "xelatex"`, including CJK font support for `zh_CN`).

## Repository Layout & Ownership Boundary

### Hand-Maintained Files (edit directly)

| Path | Purpose |
| :--- | :--- |
| `.readthedocs.yaml` | ReadTheDocs v2 build config (`ubuntu-24.04`, Python `3.12`, `requirements-docs.txt`) |
| `requirements-docs.txt` | Pinned Sphinx/MyST/Furo/bibtex/intl runtime dependencies for RTD & local builds |
| `requirements-tools.txt` | Additional crawler/HTML-parsing dependencies (`beautifulsoup4`, `requests`) |
| `docs/source/conf.py` | Sphinx config, MyST extensions, custom lexers, `READTHEDOCS_LANGUAGE` & XeLaTeX hooks |
| `docs/source/_static/css/custom.css` | Custom Furo theme CSS overrides |
| `tools/upstream_config.py` | Shared paths, upstream URL, static assets, and `HAND_MAINTAINED_SOURCE_FILES` |
| `tools/fetch_upstream.py` | Incremental HTTP sync (`ETag`/`Last-Modified` -> `304 Not Modified`) & manifest writer |
| `tools/resolve_images.py` | Image path resolution and raw-HTML image staging (`_static/upstream_images/`) |
| `tools/build_bibliography.py` | Rebuilds `bibliography.bib` from upstream HTML + validates inline/chapter citations |
| `tools/build_source.py` | Deterministic offline builder from `upstream/` into `docs/source/` |
| `tools/sync_upstream.py` | End-to-end orchestration CLI (`fetch` -> `build_source` -> `sphinx` -> `verify`) |
| `tools/verify_build.py` | Automated parity, warning, image, citation, table, and gettext verification suite |

### Generated / Synced Files (do not hand-edit)

| Path | Gitignored | Produced By |
| :--- | :---: | :--- |
| `upstream/` | Yes | `tools/fetch_upstream.py` (cached upstream `.md.txt`, `.html`, images, `searchindex.js`, `fetch_state.json`) |
| `upstream_manifest.json` | No | `tools/fetch_upstream.py` (SHA-256, ETag, Last-Modified inventory of upstream files) |
| `docs/source/contents/`, `index.md`, `bibliography.md`, `html_versions.md` | No | `tools/build_source.py` (`149` converted MyST `.md` docs; `genindex.md` skipped so Sphinx builds a real index) |
| `docs/source/images/`, `docs/source/_static/upstream_images/`, `docs/source/_static/orca.svg` | No | `tools/build_source.py` + `tools/resolve_images.py` (`282` doc images + `2` staged raw-HTML images) |
| `docs/source/bibliography.bib` | No | `tools/build_bibliography.py` (`1,287` BibTeX entries: `916` global cited + `371` chapter-only) |
| `docs/_build/` | Yes | Sphinx (`html/`, `gettext/`, `warnings_*.txt`) and `build_source.py` (`sync_report.json`) |

## Quickstart

### 1. Create virtual environment and install dependencies

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
```

For documentation builds only (e.g., CI or ReadTheDocs):

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-docs.txt
```

### 2. Full end-to-end sync, build, and verification

```powershell
.venv\Scripts\python.exe tools/sync_upstream.py --build --verify
```

Offline rebuild from an already populated `upstream/` cache:

```powershell
.venv\Scripts\python.exe tools/sync_upstream.py --offline --build --verify
```

### 3. Individual pipeline stages

```powershell
# Incremental upstream fetch (uses conditional GET; skips PDF unless --include-pdf)
.venv\Scripts\python.exe tools/fetch_upstream.py

# Deterministic offline source generation into docs/source/
.venv\Scripts\python.exe tools/build_source.py

# Manual Sphinx HTML build with warning log
.venv\Scripts\python.exe -m sphinx -b html docs/source docs/_build/html -w docs/_build/warnings_html.txt

# Manual Sphinx gettext (.pot) extraction with warning log
.venv\Scripts\python.exe -m sphinx -b gettext docs/source docs/_build/gettext -w docs/_build/warnings_gettext.txt

# Run automated parity & sanity checks
.venv\Scripts\python.exe tools/verify_build.py
```

## Extending the Pipeline

### Scheduled Upstream Sync (GitHub Actions)

`tools/fetch_upstream.py --check-only` (or `tools/sync_upstream.py --check-only`) checks `searchindex.js`, `sitemap.xml`, and `objects.inv` against `upstream/fetch_state.json` and exits with:

- `0`: upstream unchanged
- `2`: upstream changed (trigger `sync_upstream.py --build --verify` and open a PR updating `docs/source/` and `upstream_manifest.json`)
- `1`: network/check error

### Localization (`sphinx-intl` + Google Translation API)

`docs/source/conf.py` already configures `gettext_compact = False`, `locale_dirs = ["../locale"]`, and maps `READTHEDOCS_LANGUAGE=zh*` to `language = "zh_CN"` (plus `orca_zh` / `orca_en` Sphinx tags).

1. Extract `.pot` templates:
   ```powershell
   .venv\Scripts\python.exe -m sphinx -b gettext docs/source docs/_build/gettext
   ```
2. Initialize or update language `.po` catalogs (e.g., `zh_CN`):
   ```powershell
   .venv\Scripts\sphinx-intl.exe update -p docs/_build/gettext -d docs/locale -l zh_CN
   ```
3. Translate empty `msgstr` entries in `docs/locale/zh_CN/LC_MESSAGES/**/*.po` via a translation script (e.g., Google Cloud Translation API while preserving MyST roles/directives, math, and inline code), then build localized HTML:
   ```powershell
   .venv\Scripts\python.exe -m sphinx -b html -D language=zh_CN docs/source docs/_build/html_zh
   ```

### XeLaTeX PDF Generation

`docs/source/conf.py` includes a `latex_engine = "xelatex"` configuration placeholder (`a4paper`, `10pt`). Uncomment/extend it with CJK font packages (`xeCJK` / `ctex` when `orca_zh` tag is active) and run:

```powershell
.venv\Scripts\python.exe -m sphinx -b latex docs/source docs/_build/latex
```

Compile the resulting `.tex` files with `xelatex` (or `latexmk -xelatex`) to produce localized PDF manuals.
