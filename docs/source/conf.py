from __future__ import annotations

import os as _os
from pathlib import Path
import sys

from pygments.lexers.special import TextLexer

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

project = "ORCA 7.0 Manual"
copyright = "2026, FACCTs and contributors"
author = "FACCTs and contributors"
release = "7.0"

extensions = [
    "myst_parser",
    "sphinx.ext.autosectionlabel",
    "sphinx.ext.mathjax",
    "sphinxcontrib.bibtex",
    "sphinx_copybutton",
    "sphinx_design",
    "sphinx_subfigure",
    "linuxdoc.rstFlatTable",
]

source_suffix = {
    ".md": "markdown",
}

master_doc = "index"
templates_path = ["_templates"]
exclude_patterns = [
    "_build",
    "Thumbs.db",
    ".DS_Store",
    "contents/utilitiesvisualization/property_file_list.md",
]

myst_enable_extensions = [
    "amsmath",
    "attrs_block",
    "attrs_inline",
    "colon_fence",
    "deflist",
    "dollarmath",
    "substitution",
    "tasklist",
]
myst_heading_anchors = 3
myst_url_schemes = ["http", "https", "mailto"]

autosectionlabel_prefix_document = True
# depth 1 only: avoid h2 label collisions across similarly named sections;
# explicit labels and myst_heading_anchors cover intra-section references.
autosectionlabel_maxdepth = 1

numfig = True
math_number_all = True

bibtex_bibfiles = ["bibliography.bib"]
bibtex_default_style = "unsrt"

html_theme = "furo"
html_title = "ORCA 7.0 Manual"
html_logo = "_static/orca.svg"
html_static_path = ["_static"]
html_css_files = ["css/custom.css"]
html_js_files = ["js/sw_cleanup.js"]
html_copy_source = False

html_theme_options = {
    "light_css_variables": {
        "color-brand-primary": "#00aec3",
        "color-brand-content": "#00aec3",
        "admonition-font-size": "var(--font-size--normal)",
        "admonition-title-font-size": "var(--font-size--normal)",
    },
    "dark_css_variables": {
        "color-brand-primary": "#00aec3",
        "color-brand-content": "#00aec3",
        "admonition-font-size": "var(--font-size--normal)",
        "admonition-title-font-size": "var(--font-size--normal)",
        "color-code-background": "#1a1c1e",
        "color-code-foreground": "#cfd0d0",
        "color-sidebar-background": "#1a1c1e",
        "color-sidebar-background-border": "#303335",
        "color-sidebar-item-background--hover": "#1e2124",
        "color-sidebar-item-background--current": "#19292c",
    },
}

language = "en"
gettext_compact = False

# --- i18n / RTD -------------------------------------------------------------
# .po files live in docs/locale/<lang>/LC_MESSAGES/  (sphinx-intl layout)
locale_dirs = ["../locale"]

# Read the Docs passes the project language via env; map it onto Sphinx codes.
_rtd_lang = _os.environ.get("READTHEDOCS_LANGUAGE", "")
if _rtd_lang.startswith("zh"):
    language = "zh_CN"

nitpicky = False

# --- Future LaTeX / PDF build placeholder -----------------------------------
# Enable when building PDF (e.g. XeLaTeX with CJK font support for zh_CN):
# latex_engine = "xelatex"
# latex_elements = {
#     "papersize": "a4paper",
#     "pointsize": "10pt",
# }


def _install_bibtex_perf_patch() -> None:
    """Replace O(B*E*C) and O(C*D) scans in BibtexDomain with O(C+E) indexed lookups."""
    from collections import defaultdict
    from sphinxcontrib.bibtex.domain import BibtexDomain, _FilterVisitor, logger

    if getattr(BibtexDomain, "_orca_perf_patched", False):
        return

    def get_all_cited_keys(self, docnames):
        doc_order: dict[str, int] = {}
        for idx, name in enumerate(docnames):
            doc_order.setdefault(name, idx)
        fallback = len(docnames)
        for citation_ref in sorted(
            self.citation_refs,
            key=lambda c: doc_order.get(c.docname, fallback),
        ):
            for target in citation_ref.targets:
                yield target.key

    def get_filtered_entries(self, bibliography_key):
        bibliography = self.bibliographies[bibliography_key]
        cited_docs_by_key: dict[str, set[str]] = defaultdict(set)
        for citation_ref in self.citation_refs:
            docname = citation_ref.docname
            for target in citation_ref.targets:
                cited_docs_by_key[target.key].add(docname)

        empty_set: set[str] = set()
        keyprefix = bibliography.keyprefix
        for entry in self.get_entries(bibliography.bibfiles):
            key = keyprefix + entry.key
            cited_docnames = cited_docs_by_key.get(key, empty_set)
            visitor = _FilterVisitor(
                entry=entry,
                docname=bibliography_key.docname,
                cited_docnames=cited_docnames,
            )
            try:
                success = visitor.visit(bibliography.filter_)
            except ValueError as err:
                logger.warning(
                    "syntax error in :filter: expression; %s" % err,
                    location=(bibliography_key.docname, bibliography.line),
                    type="bibtex",
                    subtype="filter_syntax_error",
                )
                # recover by falling back to the default
                success = bool(cited_docnames)
            if success or entry.key in bibliography.keys:
                yield key, entry

    BibtexDomain.get_all_cited_keys = get_all_cited_keys
    BibtexDomain.get_filtered_entries = get_filtered_entries
    BibtexDomain._orca_perf_patched = True


def _rebind_foreign_documents(app, doctree) -> None:
    """Rebind nodes from sub-documents (Locale/MyST) to the main doctree.

    Sphinx's Locale transform and nested parsers can leave child nodes with
    ``node._document`` pointing to temporary sub-documents whose ``settings.env``
    still references BuildEnvironment.  Clearing those stale pointers prevents
    every ``.doctree`` pickle from embedding a ~9 MB copy of BuildEnvironment.
    """
    for node in doctree.findall():
        if getattr(node, "_document", None) not in (None, doctree):
            node._document = doctree


def _reference_language_tag(app):
    app.tags.add("orca_zh" if str(app.config.language).startswith("zh") else "orca_en")


def setup(app):
    _install_bibtex_perf_patch()
    app.connect("doctree-read", _rebind_foreign_documents, priority=999)
    app.connect("builder-inited", _reference_language_tag)
    app.add_lexer("orca", TextLexer)
    app.add_lexer("orcainput", TextLexer)
    app.add_lexer("orcainputcompound", TextLexer)
