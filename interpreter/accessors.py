# accessors.py

from .utils import luna_throw, clamp
from .eval_helpers import eval_to_int_or_throw
from .luna_types import LvMap
from .equals import luna_equals

def luna_accessor_get(eval_fn, env, accessor_get_expr):
  path = accessor_get_expr.path
  if isinstance(path, str):
    path = [path]
  if env is None:
    luna_throw(f'could not find variable: {path[0]}')
  item = env.state
  for step_idx, step in enumerate(path):
    is_first_step = step_idx == 0
    match item:
      case list() | str():
        idx = eval_to_int_or_throw(step, eval_fn, env, "list/str get accessor")
        if len(item) == 0:
          luna_throw(f'empty list has no get accessors.')
        else:
          item = item[clamp(idx, 0, len(item) - 1)]
      case LvMap():
        key = eval_fn(step, env)
        did_find_key = False
        for k, v in item.items():
          if luna_equals(k, key):
            item = v
            did_find_key = True
            break
        if not did_find_key:
          if is_first_step:
            return luna_accessor_get(eval_fn, env.parent, accessor_get_expr)
          else:
            luna_throw(f'map {item} has no key: {key}')
      case _:
        luna_throw(f'get accessors are not supported for item: {item}')
  return item

def luna_accessor_set(eval_fn, env, accessor_set_expr):
  path = accessor_set_expr.path
  if isinstance(path, str):
    path = [path]
  new_value = eval_fn(accessor_set_expr.e, env)
  is_global = accessor_set_expr.is_global
  item = env.state
  for step_idx, step in enumerate(path):
    is_first_step = step_idx == 0
    is_terminal_step = step_idx == len(path) - 1
    match item:
      case list() | str():
        idx = eval_to_int_or_throw(step, eval_fn, env, "list/str set accessor")
        if len(item) == 0:
          luna_throw(f'empty list has no set accessors.')
        idx = clamp(idx, 0, len(item) - 1)
        if is_terminal_step:
          item[idx] = new_value
          return new_value
        item = item[idx]
      case LvMap():
        key = eval_fn(step, env)
        global_set_result = None
        if is_global and not item.containskey(key) and env.parent is not None:
          return luna_accessor_set(eval_fn, env.parent, accessor_set_expr)
        if is_terminal_step:
          item.set(key, new_value)
          return new_value
        item = item.get(key)
      case _:
        luna_throw(f'set accessors are not supported for item: {item}')
