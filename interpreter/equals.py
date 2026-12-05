# equals.py

from .luna_types import Lv, LvMap, LunaVoid

# Returns whether two values are equal.
# Different types are never equal.
# Collection data structure equality is implemented as deep equality.
def luna_equals(a:Lv, b:Lv) -> bool:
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
          return all([luna_equals(a[i], b[i]) for i in range(len(a))])
        case _:
          return False
    case LvMap():
      match b:
        case LvMap():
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
    case _:
      return False

def luna_notequals(a:Lv, b:Lv) -> bool:
  return not luna_equals(a, b)
