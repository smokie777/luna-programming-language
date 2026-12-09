# equals.py

from .luna_types import Lv, LvMap, LvVoid, LvType

# Returns whether two values are equal.
# Different types are never equal.
# Collection data structure equality is implemented as deep equality.
def luna_equals(a:Lv, b:Lv) -> bool:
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
    case LvMap():
      match b:
        case LvMap():
          if a.size() != b.size():
            return False
          for a_key, a_val in a.items():
            if not b.containskvp(a_key, a_val):
              return False
          return True
    case LvVoid():
      match b:
        case LvVoid():
          return True
    case LvType():
      match b:
        case LvType():
          # two types are equal if
          # a's types are a subset of b's types.
          return a.types <= b.types
  return False

def luna_notequals(a:Lv, b:Lv) -> bool:
  return not luna_equals(a, b)
