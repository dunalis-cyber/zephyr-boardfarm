---
name: python-documentation
description: Documents boardfarm Python code — Google-style docstrings (functions, classes, Protocol interfaces), doctest examples, Sphinx site with autodoc/napoleon/MyST, README. Use when writing or reviewing docstrings, setting up or extending the Sphinx docs, or writing the README.
---

# Python documentation for boardfarm

## Docstrings (Google style) — required on every public module, class and function

```python
def try_allocate(self, board_id: int, job_id: int) -> bool:
    """Atomically allocate a free board to a job.

    The transition is a compare-and-set: it succeeds only if the board is
    still ``free`` when the write lock is held (ARCHITECTURE §6).

    Args:
        board_id: Identifier of the board to allocate.
        job_id: Identifier of the job taking the board.

    Returns:
        True if the board was allocated, False if another job took it first.

    Raises:
        RepositoryError: If the database cannot be reached.
    """
```

Rules:
- First line: one sentence, imperative mood, ends with a period.
- Sections in this order, only when relevant: `Args`, `Returns` (or `Yields`), `Raises`, `Example`.
- Types live in the signature, **not** repeated in the docstring.
- Document behaviour and contracts (atomicity, side effects, units, timeouts), not the implementation.
- `Raises` lists only exceptions the caller is expected to handle.
- Module docstring: one paragraph saying what the module is responsible for.

### Interfaces (`Protocol`)

The Protocol docstring **is the contract** every implementation must honour — document it there, and keep
implementation docstrings short (what is specific to that adapter: command used, limits, config keys).

```python
class PowerSwitch(Protocol):
    """Controls the power supply of a board.

    Implementations must be idempotent: calling ``on`` on a powered board is a no-op.
    """

    def on(self, board: BoardConfig) -> None:
        """Power the board on and return once power is applied.

        Args:
            board: Board to power, as declared in ``boards.yaml``.

        Raises:
            PowerError: If the hardware command fails.
        """
        ...
```

```python
class UhubctlPowerSwitch:
    """``PowerSwitch`` backed by ``uhubctl`` per-port power switching.

    Requires a hub with real per-port power switching (PPPS).
    """
```

### Examples

Add an `Example:` with `>>>` only for pure functions with deterministic output (parsers, state machine,
hash helpers). They run as doctests with `pytest --doctest-modules src` (default in `pyproject.toml`).
Deterministic output only; no examples that need hardware, network, filesystem or a database.

## Sphinx

Full configuration in [SPHINX_CONFIG.md](SPHINX_CONFIG.md). Summary:
- extra `docs` in `setup.py`: `sphinx`, `furo`, `myst-parser`, `sphinx-copybutton`;
- `autodoc` + `autosummary` + `napoleon` (Google only) + `myst_parser`;
- the existing `docs/ARCHITECTURE.md` is included as-is in the toctree;
- build with `sphinx-build -W` (warnings are errors).

## README checklist

```
- [ ] One-paragraph description (what it is, which hardware)
- [ ] Installation in a venv (pip install ".[controller]" / ".[agent]")
- [ ] Quick start: upload a firmware, run a job, follow the log
- [ ] Link to docs/ARCHITECTURE.md and the Sphinx docs
- [ ] License
```

## Review checklist

```
- [ ] Every public module, class, function has a docstring
- [ ] Args / Returns / Raises present and accurate
- [ ] Protocols document the full contract
- [ ] Doctest examples pass (pytest --doctest-modules)
- [ ] sphinx-build -W passes
```

---
Adapted from [wdm0006/python-skills](https://github.com/wdm0006/python-skills) (MIT), based on the
[Guide to Developing High-Quality Python Libraries](https://mcginniscommawill.com/guides/python-library-development/)
by Will McGinnis.
