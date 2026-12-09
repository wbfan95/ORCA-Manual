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


def _reference_language_tag(app):
    app.tags.add("orca_zh" if str(app.config.language).startswith("zh") else "orca_en")


def setup(app):
    app.connect("builder-inited", _reference_language_tag)
    app.add_lexer("orca", TextLexer)
    app.add_lexer("orcainput", TextLexer)
    app.add_lexer("orcainputcompound", TextLexer)
