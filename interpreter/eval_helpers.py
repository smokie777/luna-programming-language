# eval_helpers.py

from common.error_handling import LunaInterpreterError
from .expressions import Function, EvalExpr
from .interpreter_types import LvNum, LunaMap
from collections.abc import Callable
from .Env import Env
from .LunaBlueprint import LunaBlueprint

def eval_to_list_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> list:
  ret = eval_fn(e, env)
  if isinstance(ret, list):
    return ret
  raise LunaInterpreterError(f'{description} must be a List, got: {ret}')

def eval_to_function_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> Function:
  ret = eval_fn(e, env)
  if isinstance(ret, Function):
    return ret
  raise LunaInterpreterError(f'{description} must be a Function, got: {ret}')

def eval_to_number_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> LvNum:
  ret = eval_fn(e, env)
  if isinstance(ret, int | float):
    return ret
  raise LunaInterpreterError(f'{description} must be an Integer, got: {ret}')

def eval_to_int_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> int:
  ret = eval_fn(e, env)
  if isinstance(ret, int | float):
    return int(ret)
  raise LunaInterpreterError(f'{description} must be an Integer, got: {ret}')

def eval_to_map_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> LunaMap:
  ret = eval_fn(e, env)
  if isinstance(ret, LunaMap):
    return ret
  raise LunaInterpreterError(f'{description} must be a Map, got: {ret}')

def eval_to_string_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> str:
  ret = eval_fn(e, env)
  if isinstance(ret, str):
    return ret
  raise LunaInterpreterError(f'{description} must be a String, got: {ret}')

def eval_to_blueprint_or_throw(e: EvalExpr, eval_fn: Callable, env: Env, description: str) -> LunaBlueprint:
  ret = eval_fn(e, env)
  if isinstance(ret, LunaBlueprint):
    return ret
  raise LunaInterpreterError(f'{description} must be a Blueprint, got: {ret}')
