# Sphinx configuration for boardfarm

Google-style docstrings via autodoc + napoleon, an autosummary-generated API reference, Markdown (MyST)
pages, and optional ReadTheDocs deployment.

## Dependencies

Add a `docs` extra in `setup.py` (ARCHITECTURE §15):

```python
extras_require={
    # ...
    "docs": [
        "sphinx>=7.0",
        "furo>=2024.1",
        "myst-parser>=2.0",
        "sphinx-copybutton>=0.5",
    ],
},
```

Install in the venv:

```sh
pip install -e ".[controller,docs]"
```

`controller` is needed because autodoc imports every module, including the FastAPI/SQLAlchemy adapters.

## Layout

```
docs/
├── conf.py
├── index.md
├── ARCHITECTURE.md        # existing, included as-is
├── guides/                # how-to guides, added when needed
└── api/
    └── index.rst          # autosummary entry point
```

Generated stubs land in `docs/api/_autosummary/` and the build in `docs/_build/` — both git-ignored.

## conf.py

```python
"""Sphinx configuration for the boardfarm documentation."""

import importlib.metadata

project = "boardfarm"
release = importlib.metadata.version("boardfarm")

extensions = [
    "sphinx.ext.autodoc",       # pull docstrings from source
    "sphinx.ext.autosummary",   # generate API stub pages
    "sphinx.ext.napoleon",      # parse Google-style docstrings
    "sphinx.ext.intersphinx",   # cross-link to other projects' docs
    "sphinx.ext.viewcode",      # add "source" links
    "myst_parser",              # write pages in Markdown
    "sphinx_copybutton",        # copy button on code blocks
]

napoleon_google_docstring = True
napoleon_numpy_docstring = False
napoleon_include_init_with_doc = False

autodoc_typehints = "description"
autodoc_typehints_description_target = "documented"
autodoc_member_order = "bysource"
autodoc_default_options = {"members": True, "show-inheritance": True}

autosummary_generate = True

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "pydantic": ("https://docs.pydantic.dev/latest/", None),
}

source_suffix = {".rst": "restructuredtext", ".md": "markdown"}
exclude_patterns = ["_build"]

html_theme = "furo"
```

`release` comes from the installed package metadata (`setup.py`), so the version never drifts.
The package is installed in the venv, so no `sys.path` manipulation is needed for the `src/` layout.

## index.md

````markdown
# boardfarm

Self-hosted board farm running Zephyr Twister tests on physical boards.

```{toctree}
:maxdepth: 2

ARCHITECTURE
api/index
```
````

## api/index.rst

```rst
API Reference
=============

.. autosummary::
   :toctree: _autosummary
   :recursive:

   boardfarm
```

Autosummary recurses through `boardfarm.common`, `controller`, `agent`, `client`, `cli` and writes one page
per module, class and function — Protocols included, which makes the interface contracts browsable.

## Building locally

```sh
sphinx-build -W -b html docs docs/_build/html
```

`-W` turns warnings into errors (broken references, malformed docstrings). Open
`docs/_build/html/index.html`.

## ReadTheDocs (optional, once published on GitHub)

`.readthedocs.yaml`:

```yaml
version: 2
build:
  os: ubuntu-24.04
  tools:
    python: "3.11"
sphinx:
  configuration: docs/conf.py
  fail_on_warning: true
python:
  install:
    - method: pip
      path: .
      extra_requirements: [controller, docs]
```
