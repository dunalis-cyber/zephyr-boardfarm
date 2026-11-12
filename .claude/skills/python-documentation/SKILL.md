---
name: python-documentation
description: Writes and reviews Python docstrings in Google style (Args, Returns, Raises, Attributes), Protocol contracts, doctest examples, and the README. Use when adding or changing any public Python module, class or function, when ruff reports a D rule, when asked to document code, or when writing or updating README.md.
---

# Python documentation

Follows the [Google Python Style Guide §3.8](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
and [PEP 257](https://peps.python.org/pep-0257/). Enforced by ruff (see bottom).

## Docstrings (Google style) — required on every public module, class and function

```python
def try_allocate(self, board_id: int, job_id: int) -> bool:
    """Atomically allocate a free board to a job.

    The transition is a compare-and-set: it succeeds only if the board is
    still free when the write lock is held.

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
  Side effects such as mutating an argument are always stated.
- Omit `Returns` when the function returns `None`, or when the first line starts with "Return" and
  fully describes the value.
- `Raises` lists only exceptions the caller is expected to handle, never those raised on misuse of the API.
- Decorated functions and classes: document the behaviour **after** the decorator is applied, since
  that is what callers observe.
- Module docstring: one paragraph saying what the module is responsible for.
- Private helpers (`_name`) need a docstring only when their behaviour is not obvious from the name.
- Test modules and `test_*` functions need no docstring unless they carry non-obvious information
  (how to run, external dependency). Never write `"""Tests for foo."""`.

### Classes

- First line describes what an **instance** represents, never "This class...".
- Exception subclasses describe what the error represents, not when it occurs.
- Public attributes (excluding properties) go in an `Attributes:` section formatted like `Args:`.
- Properties use attribute style: `"""The device path."""`, not `"""Return the device path."""`.

```python
@dataclass(frozen=True)
class DeviceConfig:
    """A device as declared in the inventory.

    Attributes:
        name: Unique name used on the CLI.
        serial: Stable path to the serial console (``/dev/serial/by-id/...``).
        baud: Console baud rate.
    """

    name: str
    serial: str
    baud: int = 115200
```

### Interfaces (`Protocol`) and overrides

The Protocol docstring **is the contract** every implementation must honour — document it there, and keep
implementation docstrings short (what is specific to that implementation: command used, limits, config keys).

A method decorated with `@override` needs no docstring unless it refines the base contract or adds side
effects; then it documents only the differences.

```python
class PowerSwitch(Protocol):
    """Controls the power supply of a device.

    Implementations must be idempotent: calling ``on`` on a powered device is a no-op.
    """

    def on(self, device: DeviceConfig) -> None:
        """Power the device on and return once power is applied.

        Args:
            device: Device to power, as declared in the inventory.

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

Add an `Example:` with `>>>` only for pure functions with deterministic output (parsers, state machines,
hash helpers). They run as doctests with `pytest --doctest-modules <src dir>`.
Deterministic output only; no examples that need hardware, network, filesystem or a database.

## Enforcement (ruff)

```toml
[tool.ruff.lint]
extend-select = ["D", "D401"]   # D401: the google convention drops it; selecting it explicitly re-enables it (ruff 0.17)

[tool.ruff.lint.pydocstyle]
convention = "google"

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["D"]
```

`D417` (undocumented argument) stays on. Do not silence `D` rules inline; fix the docstring.

## README checklist

```
- [ ] One-paragraph description: what it is, who it is for
- [ ] Installation (venv, pip install, extras if any)
- [ ] Quick start: the shortest path from install to a visible result
- [ ] Configuration: where it lives, minimal example
- [ ] Links to further docs, if any
- [ ] License
```

## Review checklist

```
- [ ] ruff check passes with D rules enabled
- [ ] Args / Returns / Raises accurate (ruff checks presence, not truth)
- [ ] Protocols document the full contract
- [ ] Doctest examples pass (pytest --doctest-modules)
- [ ] README quick start still works
```

---
Adapted from [wdm0006/python-skills](https://github.com/wdm0006/python-skills) (MIT), based on the
[Guide to Developing High-Quality Python Libraries](https://mcginniscommawill.com/guides/python-library-development/)
by Will McGinnis.
