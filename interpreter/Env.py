# Env.py

from .utils import luna_throw
from .LunaMap import LunaMap

class Env:
  def __init__(self, parent=None):
    self.state = LunaMap()
    self.state.set('luna', LunaMap())
    self.parent = parent
    self.depth = 0
