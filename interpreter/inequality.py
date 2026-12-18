# inequality.py

from .equals import luna_equals
from .interpreter_types import LunaMap
from .expressions import EvalExpr
from common.error_handling import LunaInterpreterError

# Rules for Luna inequality:
# List/string inequality is based on length.
# boolean inequality is: True > False.
# Throws if different types are encountered, to preserve
# statements like "gt(a,b) = not lt(a,b) and not equal(a,b)"

# Returns whether a is less than b
def luna_lt(a: EvalExpr, b: EvalExpr) -> bool:
  match a:
    case str():
      match b:
        case str():
          return len(a) < len(b)
    case bool():
      match b:
        case bool():
          return b and not a
    case int() | float():
      match b:
        case bool():
          pass
        case int() | float():
          return a < b
    case list():
      match b:
        case list():
          return len(a) < len(b)
    case LunaMap():
      match b:
        case LunaMap():
          return a.size() < b.size()
  raise LunaInterpreterError(f'can\'t perform inequality check between: {b},{a}')

# Returns whether a is greater than b
def luna_gt(a: EvalExpr, b: EvalExpr) -> bool:
  return luna_lt(b, a)

# Returns whether a is less than or equal to b
def luna_lte(a: EvalExpr, b: EvalExpr) -> bool:
  return luna_lt(a, b) or luna_equals(a, b)

# Returns whether a is greater than or equal to b
def luna_gte(a: EvalExpr, b: EvalExpr) -> bool:
  return luna_lt(b, a) or luna_equals(a, b)
