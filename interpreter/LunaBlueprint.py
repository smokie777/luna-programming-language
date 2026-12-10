# LunaBlueprint.py

from typing import Self
from .LunaMap import LunaMap
from .LunaVoid import LunaVoid

# Blueprint contains information for constructing a Unit.
# Blueprint is immutable.
# Blueprint is invoked by the evaluator to create a Unit.
class LunaBlueprint():
  def __init__(
    self,
    name: str,
    parent: Self | LunaVoid,
    props: LunaMap | None = None,
  ):
    if props is None:
      props = LunaMap()
    self.name = name
    self.parent = parent
    self.props = props.shallow_copy()

  def __str__(self) -> str:
    names = []
    curr: LunaBlueprint | LunaVoid = self
    while isinstance(curr, LunaBlueprint):
      names.append(curr.name)
      curr = curr.parent
    return f'<Blueprint>{"<inherits>".join(names)}'

  # returns whether a blueprint is the same object as other blueprint,
  # or whether some blueprint parent is same object as other blueprint.
  # reference equality is used here, as luna_equals does value equality,
  # and functions, commonly used in blueprint prop values, are never value equal.
  def luna_isinstance(self, other: Self) -> bool:
    if self == other:
      return True
    if isinstance(self.parent, LunaVoid):
      return False
    return self.parent.luna_isinstance(other)

  # constructs the union map of props and all parent props
  # inherited prop values are overwritten by non-inherited prop values.
  def to_map(self) -> LunaMap:
    ret = LunaMap()
    def recurse(b: LunaBlueprint|LunaVoid):
      nonlocal ret
      if isinstance(b, LunaVoid):
        return
      recurse(b.parent)
      for k, v in b.props.items():
        ret.set(k, v)
    recurse(self)
    return ret  
  