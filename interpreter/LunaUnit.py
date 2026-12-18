# LunaUnit.py

from .LunaMap import LunaMap
from .LunaBlueprint import LunaBlueprint
from common.error_handling import LunaInterpreterError
from dataclasses import replace

# Unit is a data structure encapsulating values, methods, types, inheritance.
# Unit can only have, and must have all, properties on its Blueprint.
# Unit functions are bound to a new binding scope
# created using variables in the Unit map.
class LunaUnit():
  def __init__(self, map: LunaMap, blueprint: LunaBlueprint):
    from .expressions import Function
    m = blueprint.to_map()
    for k, v in map.items():
      if not m.containskey(k):
        raise LunaInterpreterError(f'Can\'t construct Unit with property not on Blueprint: {k}')
      m.set(k, v)
    for k, v in m.items():
      if isinstance(v, Function):
        # a new Function instance must be created for each Function,
        # so that multiple units made from the same blueprint
        # don't overwrite each other's function bindings.
        m.set(k, replace(v, binding_scope_state=m))
    m._can_add_or_delete_keys = False
    self.map = m
    self.blueprint = blueprint

  def __str__(self):
    return f'<Unit>{self.blueprint}{self.map}'
  