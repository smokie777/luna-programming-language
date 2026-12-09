# LunaUnit.py

from .LunaMap import LunaMap

# a Unit is a self-contained data structure
# consisting of key-value pairs (a LunaMap).
# Function values in a Unit are bound to a new scope
# created using the variables in the Unit LunaMap.
class LunaUnit():
  def __init__(self, map: LunaMap):
    self.map = map

  def __str__(self):
    return f'<Unit>{self.map.__str__()}'
  