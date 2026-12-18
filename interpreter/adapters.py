# value_adapters.py

from .LunaVoid import luna_void
from .LunaMap import LunaMap
from common.error_handling import LunaInterpreterError
from .interpreter_types import Lv, LunaVoid
from collections.abc import Mapping

# converts a python value into a luna value
def python_to_luna_value(value) -> Lv:
  match value:
    case str() | bool() | int() | float():
      return value
    case None:
      return luna_void
    case list():
      return [python_to_luna_value(i) for i in value]
    case Mapping():
      lunamap = LunaMap()
      for k, v in value.items():
        lunamap.set(k, python_to_luna_value(v))
      return lunamap
    case _:
      raise LunaInterpreterError(f'can\'t convert specified python value to a luna value.\ntype: {type(value)}\nvalue:{value}')

# converts a luna value into a python json value (dict)
def luna_to_json_value(value: Lv):
  match value:
    case str() | bool() | int() | float():
      return value
    case LunaVoid():
      return None
    case list():
      return [luna_to_json_value(i) for i in value]
    case LunaMap():
      if len(value.aa):
        raise LunaInterpreterError(f'can\'t convert LunaMap with unhashable keys to json.')
      d = {}
      for k, v in value.items():
        if not isinstance(k, str):
          raise LunaInterpreterError(f'json object key must be a string, got: {k}')
        d[k] = luna_to_json_value(v)
      return d
    case _:
      raise LunaInterpreterError(f'can\'t convert specified luna value to json:\ntype: {type(value)}\nvalue: {value}')
