# equals.py

from .interpreter_types import LunaMap, LunaVoid
from .expressions import EvalExpr

# Returns whether two values are equal, based on value equality.
# Different types are never equal.
# Collection data structure equality is implemented as deep equality.
def luna_equals(a: EvalExpr, b: EvalExpr) -> bool:
  match a:
    case str():
      match b:
        case str():
          return a == b
    case bool():
      match b:
        case bool():
          return a == b
    case int() | float():
      match b:
        case bool():
          return False
        case int() | float():
          return a == b
    case list():
      match b:
        case list():
          if len(a) != len(b):
            return False
          return all(luna_equals(a, b) for a, b in zip(a, b))
    case LunaMap():
      match b:
        case LunaMap():
          if a.size() != b.size():
            return False
          for a_key, a_val in a.items():
            if not b.containskvp(a_key, a_val):
              return False
          return True
    case LunaVoid():
      match b:
        case LunaVoid():
          return True
  return False

def luna_notequals(a: EvalExpr, b: EvalExpr) -> bool:
  return not luna_equals(a, b)
