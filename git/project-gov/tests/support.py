"""Shared test setup: the repository's root and its files, tools/ on the import path, and loading scripts as modules."""
from __future__ import annotations

import importlib.util
import os
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Only the governance-as-code skeleton has the bootstrap: there, its root is two folders up. A project's copy has none.
SKELETON = ROOT.parents[1] if (ROOT / "tools" / "workspace" / "new_project.py").is_file() else None
LOCAL = {".git", ".claude", ".agents", ".gitnexus", "graphify-out", "node_modules", "dist", "local", "__pycache__"}
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))


def files(folder: Path, *suffixes: str) -> Iterator[Path]:
    """The files under a folder with these suffixes, in order, without the local and generated folders."""
    for path, folders, names in os.walk(folder):
        folders[:] = sorted(set(folders) - LOCAL)
        yield from (Path(path, name) for name in sorted(names) if name.endswith(suffixes))


def load_script(relative: str, name: str):
    """Import a script that is not in a package (prd/sync/*.py) as a module."""
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses look their module up while the module is still loading
    spec.loader.exec_module(module)
    return module
