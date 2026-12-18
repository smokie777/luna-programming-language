# Env.py

from .LunaMap import LunaMap

class Env:
  def __init__(
    self,
    parent: "Env | None" = None
  ):
    self.state = LunaMap()
    self.parent = parent
    self.depth: int = 0
