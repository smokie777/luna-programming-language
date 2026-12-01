# Env.py

from .utils import luna_throw
from .expressions import Map

class Env:
  def __init__(self, parent=None):
    self.state = Map()
    self.parent = parent
    self.depth = 0
