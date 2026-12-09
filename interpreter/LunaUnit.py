# LunaUnit.py

from .interpreter_types import LvUnit

# a Unit is a self-contained data structure
# consisting of key-value pairs (a LunaMap).
# Function values in a Unit are bound to a new scope
# created using the variables in the Unit LunaMap.
class LunaUnit(LvUnit):
  def __init__(self, map):
    self.map = map

  def __str__(self):
    return f'<Unit>{self.map.__str__()}'
  