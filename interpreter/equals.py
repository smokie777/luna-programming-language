# equals.py

from .interpreter_types import LunaMap, LunaVoid
from .expressions import EvalExpr

# Returns whether two values are equal, based on value deep equality.
# Different types are never equal.
# Values with no "value equality" meaning instead compare using reference equality.
def luna_equals(a: EvalExpr, b: EvalExpr) -> bool:
  match a:
    case str():
      match b:
        case str():
          return a == b
        case _:
          return False
    case bool():
      match b:
        case bool():
          return a == b
        case _:
          return False
    case int() | float():
      match b:
        case bool():
          return False
        case int() | float():
          return a == b
        case _:
          return False
    case list():
      match b:
        case list():
          if len(a) != len(b):
            return False
          return all(luna_equals(a, b) for a, b in zip(a, b))
        case _:
          return False
    case LunaMap():
      match b:
        case LunaMap():
          if a.size() != b.size():
            return False
          for a_key, a_val in a.items():
            if not b.containskvp(a_key, a_val):
              return False
          return True
        case _:
          return False
    case LunaVoid():
      match b:
        case LunaVoid():
          return True
        case _:
          return False
  return a == b

def luna_notequals(a: EvalExpr, b: EvalExpr) -> bool:
  return not luna_equals(a, b)
