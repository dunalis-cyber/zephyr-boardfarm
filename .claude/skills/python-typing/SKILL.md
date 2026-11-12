---
name: python-typing
description: Applies explicit static typing to Python code: every function, attribute and local variable annotated, Final constants, Protocol interfaces, Literal and NewType, no Any, mypy --strict clean. Use when writing or reviewing any Python code, when mypy or ruff ANN/UP reports an error, or when asked about types, annotations or typing.
---

# Python typing

Everything is typed, explicitly, at the point of definition. Types are documentation the tools can check.
Target Python 3.12+ (`typing.override`, PEP 695 generics, `type` aliases), modern syntax only.

## Rules

- **Every function fully typed**: all parameters and the return type, including `-> None`. Also `self`-only
  methods, `__init__`, lambdas assigned to names (prefer a `def`), and private helpers.
- **Every variable annotated** at its first assignment: module constants, class and instance attributes,
  locals.
  ```python
  DEFAULT_TIMEOUT_S: Final[int] = 1800
  retries: int = 0
  boards: list[Board] = []
  self._lock: threading.Lock = threading.Lock()
  ```
  Only exceptions, because Python cannot annotate them inline: loop variables, `with ... as` targets,
  comprehension variables, `_`, and unpacking targets. Neither mypy nor ruff enforces local annotations,
  so reviews must.
- **Constants are `Final`**. Enum members over bare string constants when the set is closed.
- **Modern syntax**: `list[int]`, `dict[str, Board]`, `X | None`, `Self`, `type X = ...`.
  Never `typing.List`, `Optional`, `Union`.
- **No `Any`**, explicit or implicit. Untyped third-party code gets a `Protocol` describing the part you use,
  or a stub. `object` when you really accept anything and only pass it through.
- **No `# type: ignore`** without an error code and a comment saying why: `# type: ignore[import-untyped]  # no stubs for uhubctl`.
- **No `cast()`** to make an error go away. Narrow with `isinstance`, `match`, a `TypeGuard`, or restructure.
- **Interfaces are `Protocol`** classes, implementations are plain classes. Callers depend on the Protocol.
  Mark implementations with `@override` on each method they implement.
- **Precise over broad**: `Literal["on", "off"]` over `str`, `Sequence[X]` / `Mapping[K, V]` for read-only
  parameters, concrete `list` / `dict` for return values you own, `NewType("BoardId", str)` when two strings
  must not be mixed.
- **Structured data** is a `@dataclass(frozen=True)`, a `NamedTuple` or a Pydantic model, never a `dict`
  with known keys. `TypedDict` only at JSON boundaries.
- **Callables** are typed with `Callable[[Arg1, Arg2], Ret]` or a callback `Protocol` when they have
  keyword arguments or defaults.
- **Generics** use PEP 695 syntax: `def first[T](items: Sequence[T]) -> T:`.
- **Narrowing**: handle `None` right where it can appear. No `assert x is not None` scattered through the
  code; if a value can never be `None` at that point, fix the type upstream.
- **Return types are honest**: a function that can fail returns `X | None` or raises, never a sentinel
  like `-1` or `""`.

## Example

```python
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Final, Literal, NewType, Protocol, override

BoardId = NewType("BoardId", str)
PowerState = Literal["on", "off"]

DEFAULT_BAUD: Final[int] = 115200


@dataclass(frozen=True)
class Board:
    """A board as declared in the inventory."""

    id: BoardId
    serial: str
    baud: int = DEFAULT_BAUD


class PowerSwitch(Protocol):
    """Controls the power supply of a board."""

    def set(self, board: Board, state: PowerState) -> None: ...


class UhubctlPowerSwitch:
    """``PowerSwitch`` backed by ``uhubctl``."""

    def __init__(self, hub_ports: Mapping[BoardId, int]) -> None:
        self._hub_ports: Mapping[BoardId, int] = hub_ports

    @override
    def set(self, board: Board, state: PowerState) -> None:
        port: int = self._hub_ports[board.id]
        ...


def find(boards: Sequence[Board], board_id: BoardId) -> Board | None:
    """Return the board with the given id, or None if absent."""
    for board in boards:
        if board.id == board_id:
            return board
    return None
```

## Enforcement

```toml
[tool.mypy]
python_version = "3.12"
strict = true
warn_unreachable = true
enable_error_code = ["ignore-without-code", "redundant-expr", "truthy-bool"]

[tool.ruff.lint]
extend-select = ["ANN", "UP", "TC", "PYI"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["ANN"]
```

`ANN` catches missing function annotations, `UP` rewrites legacy `typing` syntax, `TC` moves import-only
types under `TYPE_CHECKING`. `mypy --strict` must be clean, no baseline, no global ignore.

## Review checklist

```
- [ ] mypy --strict clean, ruff ANN/UP clean
- [ ] Every local and attribute annotated (tools do not check this)
- [ ] No Any, no cast, no type: ignore without code + reason
- [ ] Protocols for every interface, @override on implementations
- [ ] Literal / NewType / Final where the value set is closed
- [ ] No sentinel return values
```
