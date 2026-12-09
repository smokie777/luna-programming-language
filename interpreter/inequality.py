# inequality.py

from .equals import luna_equals
from .interpreter_types import Lv, LunaMap
from .utils import luna_throw

# Rules for Luna inequality:
# List/string inequality is based on length.
# boolean inequality is: True > False.
# Throws if different types are encountered, to preserve
# statements like "gt(a,b) = not lt(a,b) and not equal(a,b)"

# Returns whether a is less than b
def luna_lt(a: Lv, b: Lv) -> bool:
  match a:
    case str():
      match b:
        case str():
          return len(a) < len(b)
        case _:
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
    case bool():
      match b:
        case bool():
          return b and not a
        case _:
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
    case int() | float():
      match b:
        case bool():
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
        case int() | float():
          return a < b
        case _:
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
    case list():
      match b:
        case list():
          return len(a) < len(b)
        case _:
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
    case LunaMap():
      match b:
        case LunaMap():
          return a.size() < b.size()
        case _:
          luna_throw(f'can\'t perform inequality check between: {b},{a}')
    case _:
      luna_throw(f'can\'t perform inequality check between: {b},{a}')


# Returns whether a is greater than b
def luna_gt(a: Lv, b: Lv) -> bool:
  return luna_lt(b, a)

# Returns whether a is less than or equal to b
def luna_lte(a: Lv, b: Lv) -> bool:
  return luna_lt(a, b) or luna_equals(a, b)

# Returns whether a is greater than or equal to b
def luna_gte(a: Lv, b: Lv) -> bool:
  return luna_lt(b, a) or luna_equals(a, b)
