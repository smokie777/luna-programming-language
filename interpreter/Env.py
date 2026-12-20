# Env.py

from .LunaMap import LunaMap
from pathlib import Path
from common.error_handling import LunaFilesystemError

class Env:
  def __init__(
    self,
    parent: "Env | None" = None,
    base_path: Path | None = None
  ):
    self.state = LunaMap()
    self.parent = parent
    self.depth: int = parent.depth + 1 if parent else 0
    _base_path: Path | None = base_path if base_path else (
      parent.base_path if parent else None
    )
    if _base_path is None:
      raise LunaFilesystemError("Env base_path cannot be None")
    self.base_path: Path = _base_path
