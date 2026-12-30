# accessors.py

from .utils import clamp
from common.error_handling import LunaInterpreterError
from common.luna_filesystem import luna_readfile, get_abs_path
from tokenizer.luna_tokenize import luna_tokenize
from parser.luna_parse import luna_parse
from .eval_helpers import eval_to_int_or_throw
from .interpreter_types import LunaMap, LunaUnit, LunaVoid
from .expressions import AccessorGet, AccessorSet, Import
from .Env import Env
from collections.abc import Callable
from typing import Any
from .LunaVoid import luna_void

def _resolve_scope(env: Env, key) -> Env:
  scope = env
  while scope.parent is not None:
    if scope.state.containskey(key):
      return scope
    scope = scope.parent
  return scope

def luna_accessor_get(eval_fn: Callable, env: Env, accessor_get_expr: AccessorGet):
  path = accessor_get_expr.path
  if isinstance(path, str):
    path = [path]
  first_key = eval_fn(path[0], env)
  item: Any = _resolve_scope(env, first_key).state
  for step_idx, step in enumerate(path):
    is_terminal_step = step_idx == len(path) - 1
    match item:
      case list() | str():
        idx = eval_to_int_or_throw(step, eval_fn, env, "list/str get accessor")
        if len(item) == 0:
          raise LunaInterpreterError(f'empty list has no get accessors.')
        idx = clamp(idx, 0, len(item) - 1)
        if is_terminal_step:
          return item[idx]
        item = item[idx]
      case LunaMap() | LunaUnit():
        if isinstance(item, LunaUnit):
          item = item.map
        key = first_key if step_idx == 0 else eval_fn(step, env)
        if is_terminal_step:
          return item.get(key)
        item = item.get(key)
      case _:
        raise LunaInterpreterError(f'get accessors are not supported for item: {item}')

def luna_accessor_set(eval_fn: Callable, env: Env, accessor_set_expr: AccessorSet):
  path = accessor_set_expr.path
  if isinstance(path, str):
    path = [path]
  new_value = eval_fn(accessor_set_expr.e, env)
  is_global = accessor_set_expr.is_global
  first_key = eval_fn(path[0], env)
  item: Any = _resolve_scope(env, first_key).state if is_global else env.state
  for step_idx, step in enumerate(path):
    is_terminal_step = step_idx == len(path) - 1
    match item:
      case list() | str():
        idx = eval_to_int_or_throw(step, eval_fn, env, "list/str set accessor")
        if len(item) == 0:
          raise LunaInterpreterError(f'empty list has no set accessors.')
        idx = clamp(idx, 0, len(item) - 1)
        if is_terminal_step:
          if isinstance(item, str):
            raise LunaInterpreterError(f'string is immutable: {item}')
          item[idx] = new_value
          return new_value
        item = item[idx]
      case LunaMap() | LunaUnit():
        if isinstance(item, LunaUnit):
          item = item.map
        key = first_key if step_idx == 0 else eval_fn(step, env)
        if is_terminal_step:
          item.set(key, new_value)
          return new_value
        item = item.get(key)
      case _:
        raise LunaInterpreterError(f'set accessors are not supported for item: {item}')

def luna_import(eval_fn: Callable, env: Env, import_expr: Import) -> LunaVoid:
  import_rel_path = import_expr.file_rel_path
  accessor_paths = import_expr.accessor_paths
  import_abs_path = get_abs_path(import_rel_path, env.base_path)
  if import_abs_path in env.import_cache:
    import_env = env.import_cache[import_abs_path]
  else:
    import_source = luna_readfile(import_abs_path)
    ast = luna_parse(luna_tokenize(import_source, import_rel_path))
    import_env = Env(None, import_abs_path.parent)
    import_env.import_cache = env.import_cache
    eval_fn(ast, import_env)
    env.import_cache[import_abs_path] = import_env
  for identifier in accessor_paths:
    if import_env.state.containskey(identifier):
      env.state.set(identifier, import_env.state.get(identifier))
    else:
      raise LunaInterpreterError(f'imported file {import_rel_path} does not contain top-level accessor: {identifier}')
  return luna_void
