---
name: python-hexagonal
description: Applies hexagonal architecture (ports and adapters) to Python code: domain, ports, adapters and composition root layers, Protocol ports for both driven dependencies and domain services, fakes and stubs for tests, and the import-boundary test. Use when adding a feature, service, port, adapter, CLI command or API route, when touching anything under domain/, ports/, adapters/ or main.py, or when deciding where a piece of code belongs.
---

# Hexagonal architecture (ports and adapters)

Business logic sits at the centre and knows nothing about frameworks, hardware or storage.
Everything external is plugged in through interfaces (the **ports**), implemented by **adapters**.
Hardware, storage or transport can change without touching the business logic, and the business
logic is testable with in-memory fakes.

## Layers

```
src/<package>/
├── domain/      Entities, state machines, services (use cases).
├── ports/       typing.Protocol interfaces: driven (what the domain needs)
│                and driving (what the domain offers, implemented by services).
├── adapters/    Implementations of the driven ports and entry points. One sub-package per concern.
└── main.py      Composition root.

tests/
├── fakes/       In-memory fakes, one per port, driven and driving.
└── test_layers.py   Checks that domain/ and ports/ do not import adapters/.
```

| Layer | Contains | May import |
|---|---|---|
| `domain` | entities, state machine, services | stdlib, own `ports` — **no framework** (no HTTP, ORM, subprocess, filesystem, clock) |
| `ports` | `Protocol` interfaces: driven ports and driving ports | stdlib, `domain` models |
| `adapters` | driven adapters (db, storage, hardware, transport, clock) and driving adapters (HTTP API, CLI) | anything |
| `main.py` | reads config, builds adapters, injects them into services | anything |

## Rules

- **Dependencies point inwards**: `adapters` → `ports` → `domain`, never the reverse. Inside the domain,
  entities never import `ports`; only services do. That is what keeps `ports` → entities free of cycles.
- **The domain makes no system call**: no subprocess, no file, no network, no `time.time()`. Those are ports.
- **Services receive their ports through the constructor**; they never instantiate an adapter.
- **One composition root**: `main.py` reads the configuration, selects implementations through a plain
  `name → class` mapping, builds them and injects them. Nowhere else constructs an adapter.
- **Every port has a fake** in `tests/fakes/`. Domain and service tests use fakes only, never real hardware,
  network or database. Fakes are plain classes, not mocks.
- **Atomicity belongs to ports**: a repository exposes compare-and-set operations (`try_allocate`,
  `try_transition`) rather than letting the domain read-then-write.
- **Ports are small and named after the need**, not the technology: `PowerSwitch`, not `UhubctlClient`.
  A port with one implementation is still a port if the domain must not know the technology behind it.
- **Adapters hold no business rules**. If an adapter contains an `if` about the domain, that `if` belongs
  in the domain.
- **Services are ports too**: every service is exposed through a driving `Protocol` in `ports/`, and the
  service class implements it. Driving adapters (CLI, HTTP) depend on the Protocol, never on the concrete
  service, so they are tested with a stub service, without the domain or any driven adapter.
- **Driving adapters are thin**: a CLI command or HTTP route parses input, calls one service method,
  formats the result. No logic.

## Where does this code go?

| It... | Goes in |
|---|---|
| decides what should happen (allocation, state transition, outcome) | `domain` |
| describes something the domain needs from the outside | `ports` |
| talks to a process, file, socket, database, device | `adapters` |
| parses CLI args or HTTP requests | `adapters` (driving) |
| chooses which adapter to use | `main.py` |

## Example

```python
# ports/power.py
class PowerSwitch(Protocol):
    """Controls the power supply of a board. Implementations are idempotent."""

    def set(self, board: Board, state: PowerState) -> None: ...


# ports/recovery.py  (driving port: what the domain offers)
class Recovery(Protocol):
    """Brings a board that stopped responding back to a known state."""

    def recover(self, board: Board) -> None: ...


# domain/recovery.py
class RecoveryService:
    """``Recovery`` implemented by a power cycle."""

    def __init__(self, power: PowerSwitch, clock: Clock) -> None:
        self._power: PowerSwitch = power
        self._clock: Clock = clock

    @override
    def recover(self, board: Board) -> None:
        self._power.set(board, "off")
        self._clock.sleep(board.power_cycle_delay_s)
        self._power.set(board, "on")


# adapters/power/uhubctl.py
class UhubctlPowerSwitch:
    """``PowerSwitch`` backed by ``uhubctl``."""

    @override
    def set(self, board: Board, state: PowerState) -> None:
        subprocess.run(["uhubctl", "-l", board.hub, "-p", str(board.port), "-a", state], check=True)


# main.py
POWER_DRIVERS: Final[Mapping[str, Callable[[], PowerSwitch]]] = {"uhubctl": UhubctlPowerSwitch, "none": NoopPowerSwitch}

def build(config: Config) -> Recovery:
    power: PowerSwitch = POWER_DRIVERS[config.power.driver]()
    return RecoveryService(power=power, clock=SystemClock())


# adapters/cli/recover.py  (driving adapter: depends on the port, not the service)
def recover_command(recovery: Recovery, board: Board) -> int:
    recovery.recover(board)
    return 0


# tests/fakes/power.py  (fake of a driven port, used to test the service)
class FakePowerSwitch:
    def __init__(self) -> None:
        self.calls: list[tuple[Board, PowerState]] = []

    def set(self, board: Board, state: PowerState) -> None:
        self.calls.append((board, state))


# tests/fakes/recovery.py  (stub of a driving port, used to test the CLI / API)
class StubRecovery:
    def __init__(self) -> None:
        self.recovered: list[Board] = []

    def recover(self, board: Board) -> None:
        self.recovered.append(board)
```

## Boundary test

```python
# tests/test_layers.py
import ast
from pathlib import Path
from typing import Final

SRC: Final[Path] = Path(__file__).parent.parent / "src" / "<package>"
FORBIDDEN_IN_CORE: Final[frozenset[str]] = frozenset({"subprocess", "httpx", "sqlalchemy", "fastapi"})

def _imports(path: Path) -> set[str]:
    tree: ast.Module = ast.parse(path.read_text())
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names

def test_domain_and_ports_do_not_import_adapters() -> None:
    for layer in ("domain", "ports"):
        for py in (SRC / layer).rglob("*.py"):
            bad: set[str] = {n for n in _imports(py) if "adapters" in n or n.split(".")[0] in FORBIDDEN_IN_CORE}
            assert not bad, f"{py.relative_to(SRC)} imports {bad}"
```

## Review checklist

```
- [ ] New external interaction → a port + an adapter + a fake, not a direct call from the domain
- [ ] Service constructors take ports only; no adapter built outside main.py
- [ ] Every service has a driving Protocol; CLI / API code is typed against it and tested with a stub
- [ ] No business rule in an adapter, no I/O in the domain
- [ ] test_layers.py passes
- [ ] Domain tests run without hardware, network or database
```
