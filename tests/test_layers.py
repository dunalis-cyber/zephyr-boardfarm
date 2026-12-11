import ast
from pathlib import Path
from typing import Final

SRC: Final[Path] = Path(__file__).parent.parent / "src" / "zephyr_boardfarm"
FORBIDDEN_IN_CORE: Final[frozenset[str]] = frozenset(
    {"http", "os", "pathlib", "socket", "sqlite3", "subprocess", "time"}
)


def _imports(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def test_domain_and_ports_do_not_import_adapters() -> None:
    for layer in ("domain", "ports"):
        files: list[Path] = list((SRC / layer).rglob("*.py"))
        assert files
        for file in files:
            bad: set[str] = {n for n in _imports(file) if "adapters" in n or n.split(".")[0] in FORBIDDEN_IN_CORE}
            assert not bad, f"{file.relative_to(SRC)} imports {bad}"
