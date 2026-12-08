"""Template smoke test: every module in src/ imports. Keep it; add real tests beside it."""
import importlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_all_modules_import() -> None:
    modules = [p.relative_to(ROOT).with_suffix("").as_posix().replace("/", ".") for p in (ROOT / "src").rglob("*.py")]
    assert modules
    for module in modules:
        importlib.import_module(module)
