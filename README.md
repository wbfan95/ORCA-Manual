# ORCA 7.0 Manual — Reproducible ReadTheDocs & i18n Pipeline

Reproducible Sphinx source mirror, verification suite, and localization-ready build pipeline for the **ORCA 7.0 Manual** (synced from `https://www.faccts.de/docs/orca/7.0/manual/`).

## Why ReadTheDocs / Sphinx + MyST + Furo + gettext (`sphinx-intl`)

- **Native parity with upstream ORCA 7.0 docs**: The upstream manual is built with Sphinx, MyST-Parser (`.md`), Furo, `sphinxcontrib-bibtex`, `sphinx-design`, `sphinx-subfigure`, `linuxdoc.rstFlatTable`, `sphinx-copybutton`, and MathJax. Rebuilding in the exact same stack preserves equations, subfigures, `flat-table` row/col spans, custom ORCA input lexers (`orca`, `orcainput`, `orcainputcompound`), and exact `[1]`–`[916]` citation numbering.
- **First-class localization (`gettext` + `sphinx-intl`)**: Sphinx extracts `147` `.pot` message catalogs (`26,795` translatable `msgid` entries) with `gettext_compact = False` and `locale_dirs = ["../locale"]`. Translated `.po` files plug directly into `docs/locale/<lang>/LC_MESSAGES/` and ReadTheDocs builds via the `READTHEDOCS_LANGUAGE` hook in `docs/source/conf.py`.
- **Single source for Web & PDF**: The same MyST source tree targets ReadTheDocs HTML (`furo`) and future XeLaTeX PDF builds (`latex_engine = "xelatex"`, including CJK font support for `zh_CN`).

## Repository Layout & Ownership Boundary

### Hand-Maintained Files (edit directly)

| Path | Purpose |
| :--- | :--- |
| `.readthedocs.yaml` | ReadTheDocs v2 build config (`ubuntu-24.04`, Python `3.12`, `pre_build` `.po` -> `.mo` compile) |
| `.github/workflows/deploy-pages.yml` | GitHub Pages auto-deploy on `push` to `main`: builds `zh_CN` at `/` and `en` at `/en/` |
| `.github/workflows/docs-build.yml` | PR & manual CI check: POT extraction, `check_translation.py`, EN + `zh_CN` HTML builds, 0-warning checks |
| `.env.example` | Placeholder template for `GOOGLE_CLOUD_KEY` (Gemini), `GEMINI_MODEL`, and optional `GOOGLE_TRANSLATE_KEY` (`google-v2`) |
| `requirements-docs.txt` | Pinned Sphinx/MyST/Furo/bibtex/intl runtime dependencies for RTD & local builds |
| `requirements-tools.txt` | Additional crawler/HTML/PO tooling dependencies (`beautifulsoup4`, `requests`, `polib`) |
| `docs/source/conf.py` | Sphinx config, MyST extensions, custom lexers, `READTHEDOCS_LANGUAGE`, BibTeX O(C+E) & `_rebind_foreign_documents` build speedup, XeLaTeX hooks |
| `docs/source/_static/css/custom.css` | Custom Furo theme CSS overrides |
| `docs/source/_static/js/sw_cleanup.js` | Cleans stale root-origin Service Worker caches under project subpaths (e.g., `/ORCA-Manual`) |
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
| `docs/source/contents/`, `index.md`, `bibliography.md` | No | `tools/build_source.py` (`148` converted MyST `.md` docs; `genindex.md` & `html_versions.md` skipped) |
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

### Localization & Translation (`zh_CN`)

`docs/source/conf.py` configures `gettext_compact = False`, `locale_dirs = ["../locale"]`, and maps `READTHEDOCS_LANGUAGE=zh*` to `language = "zh_CN"` (activating `orca_zh` / `orca_en` Sphinx tags).

#### Terminology & Localization Assets

- **Terminology (`docs/terms/`, `tools/export_glossary.py`)**: `docs/terms/glossary_orca7.csv` (master glossary), `docs/terms/glossary_llm.json`, `docs/terms/glossary_google_v3.csv`, and `docs/terms/property_reference_zh.json`, regenerated via `tools/export_glossary.py`.
- **Localization layout & guides (`docs/locale/`)**:
  - `docs/locale/zh_CN/LC_MESSAGES/*.po` (`147` `.po` catalogs; **100.0% translated**: `26,795 / 26,795` entries, `0` untranslated, `0` fuzzy)
  - `docs/locale/PROGRESS.md` (auto-generated chapter completion summary)
  - `docs/locale/fuzzy_tm.jsonl` (fuzzy translation memory candidates for review)
  - `docs/locale/TERMINOLOGY_DECISIONS.md` and `docs/locale/TRANSLATION_GUIDE.md`
  - Binary `.mo` files (`docs/locale/**/*.mo`) and scratch exports (`docs/locale/_work/`) are gitignored; ReadTheDocs compiles `.po` -> `.mo` automatically via `build.jobs.pre_build` in `.readthedocs.yaml`.

#### Translation & QA CLI Workflow

1. **Migrate ORCA 6 `.po` catalogs into ORCA 7 `.pot`**:
   ```powershell
   .venv\Scripts\python.exe tools/migrate_orca6_po.py
   ```
2. **Manage incremental batches (`tools/po_workflow.py`)**:
   ```powershell
   .venv\Scripts\python.exe tools/po_workflow.py stats
   .venv\Scripts\python.exe tools/po_workflow.py export_many   # or: export / import / compile
   ```
3. **LLM / MT-assisted translation (`tools/translate_po.py`, `tools/benchmark_translation.py`)**:
   Copy `.env.example` to `.env` (never commit `.env`) and set `GOOGLE_CLOUD_KEY` (for Gemini; default model: `gemini-3.1-flash-lite-preview`) or optional `GOOGLE_TRANSLATE_KEY` (for `--backend google-v2`).
   ```powershell
   # Preview payload without API calls
   .venv\Scripts\python.exe tools/translate_po.py --po contents/preface/foreword.po --dry-run

   # Translate via Gemini with rate-limit/batch controls and fuzzy TM hints
   .venv\Scripts\python.exe tools/translate_po.py --po contents/preface/foreword.po `
     --model gemini-3.1-flash-lite-preview --batch-size 12 --max-chars 8000 `
     --rpm-delay 4.5 --thinking-budget 0 --use-fuzzy-tm

   # Alternative Google Cloud Translation v2 backend (uses GOOGLE_TRANSLATE_KEY)
   .venv\Scripts\python.exe tools/translate_po.py --backend google-v2 --po contents/preface/foreword.po

   # Benchmark configured models (writes docs/_build/translation_benchmark.json)
   .venv\Scripts\python.exe tools/benchmark_translation.py
   ```
4. **Deterministic QA screening & PO/MO/HTML parity (`tools/screen_translation.py`, `tools/check_translation.py`)**:
   ```powershell
   # Screen all 4 chapter groups for placeholder/tag/glossary issues
   .venv\Scripts\python.exe tools/screen_translation.py --all --strict

   # Compile .mo and strictly enforce 100% completeness (0 untranslated, 0 fuzzy, 0 MO diff)
   .venv\Scripts\sphinx-intl.exe build -d docs/locale
   .venv\Scripts\python.exe tools/check_translation.py --write-progress
   ```
5. **Build English & Chinese HTML locally** (`docs/source/conf.py` includes `_install_bibtex_perf_patch` for O(C+E) BibTeX lookups and `_rebind_foreign_documents` to avoid embedding `BuildEnvironment` in `.doctree` pickles, cutting clean `zh_CN` HTML build time by ~9x to ~3 min):
   ```powershell
   .venv\Scripts\python.exe -m sphinx -b html docs/source docs/_build/html -w docs/_build/warnings_en.txt
   $env:READTHEDOCS_LANGUAGE="zh_CN"; .venv\Scripts\python.exe -m sphinx -b html docs/source docs/_build/html_zh -w docs/_build/warnings_zh.txt
   .venv\Scripts\python.exe tools/check_translation.py --html
   ```

### GitHub Pages Automatic Deployment

`.github/workflows/deploy-pages.yml` runs on every `push` to `main` (and `workflow_dispatch`): it runs gettext extraction, `sphinx-intl build`, strict `check_translation.py` (without `--allow-untranslated`, enforcing 100% completion, 0 fuzzy, 0 MO diffs), English + `zh_CN` HTML builds with 0-warning assertions, `check_translation.py --html`, and deploys a combined `site/` artifact with Chinese HTML at `/` and English HTML at `/en/` (with `.nojekyll`). PR checks run via `.github/workflows/docs-build.yml` (also enforcing strict `check_translation.py`).

To activate GitHub Pages in the repository, set **Settings -> Pages -> Source** to **GitHub Actions**. Keeping the repository name `ORCA-Manual` gives the canonical URL `https://wbfan95.github.io/ORCA-Manual/` (Chinese at `/`, English at `/en/`). Note that GitHub Pages project subpaths are **case-sensitive** and match the exact repository name (`ORCA-Manual`), so lowercase `/orca-manual/` returns `404` unless the repository itself is lowercase `orca-manual` or a redirect page is placed in `wbfan95.github.io`. When hosting under a root user-site Chirpy Jekyll blog with PWA enabled, add `pwa.cache.deny_paths: ["/ORCA-Manual"]` in the root blog's `_config.yml` alongside `docs/source/_static/js/sw_cleanup.js` so the root Service Worker does not intercept `/ORCA-Manual/` subpaths.

### XeLaTeX PDF Generation

`docs/source/conf.py` includes a `latex_engine = "xelatex"` configuration placeholder (`a4paper`, `10pt`). Uncomment/extend it with CJK font packages (`xeCJK` / `ctex` when `orca_zh` tag is active) and run:

```powershell
.venv\Scripts\python.exe -m sphinx -b latex docs/source docs/_build/latex
```

Compile the resulting `.tex` files with `xelatex` (or `latexmk -xelatex`) to produce localized PDF manuals.
