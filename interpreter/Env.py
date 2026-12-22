# Env.py

from .LunaMap import LunaMap
from pathlib import Path
from common.error_handling import LunaFilesystemError

# Env is a runtime environment, also called a scope.
class Env:
  def __init__(
    self,
    parent: "Env | None" = None,
    base_path: Path | None = None
  ):
    # holds variables defined in the scope
    self.state = LunaMap()

    # pointer to parent scope
    self.parent = parent

    # scope depth, for managing recursion limit
    self.depth: int = parent.depth + 1 if parent else 0

    # abs path of the directory from which luna code was run
    _base_path: Path | None = base_path if base_path else (
      parent.base_path if parent else None
    )
    if _base_path is None:
      raise LunaFilesystemError("Env base_path cannot be None")
    self.base_path: Path = _base_path

    # maps imported file abs path to imported file top-level env
    self.import_cache: dict[Path, Env] = parent.import_cache if parent else {}

    # root env stores builtins
    if self.parent is None:
      from .builtins.index import builtins
      for k, v in builtins:
        self.state.set(k, v)
