# eval_helpers.py

from common.error_handling import LunaInterpreterError, LunaRuntimeError
from .expressions import Function, EvalExpr, validate_chain
from .signals import BreakSignal, ReturnSignal, ContinueSignal
from .interpreter_types import LvNum, LunaMap, Lv
from collections.abc import Callable
from .Env import Env
from .LunaBlueprint import LunaBlueprint
from .operators import EqualityOp, AdditionOp, MultiplicationOp
from common.mappings import EQUALITY_OP_TO_EVAL_FN, ADDITION_OP_TO_EVAL_FN, MULTIPLICATION_OP_TO_EVAL_FN
from .LunaVoid import luna_void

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

def eval_equality_chain(
  items: list,
  operators: list[EqualityOp],
  should_eval_items: bool,
  eval_fn: Callable,
  env: Env,
) -> bool:
  validate_chain(items, operators, "EqualityChain")
  def resolve_item(item):
    return eval_fn(item, env) if should_eval_items else item
  prev = None
  curr = resolve_item(items[0])
  for idx, equality_op in enumerate(operators):
    prev = curr
    curr = resolve_item(items[idx + 1])
    result = EQUALITY_OP_TO_EVAL_FN[equality_op](prev, curr)
    if not result:
      return False
  return True

def eval_addition_chain(
  items: list,
  operators: list[AdditionOp],
  should_eval_items: bool,
  eval_fn: Callable,
  env: Env,
) -> Lv:
  validate_chain(items, operators, "AdditionChain")
  def resolve_item(item):
    return eval_fn(item, env) if should_eval_items else item
  acc = resolve_item(items[0])
  for idx, addition_op in enumerate(operators):
    acc = ADDITION_OP_TO_EVAL_FN[addition_op](
      acc,
      resolve_item(items[idx + 1])
    )
  return acc

def eval_multiplication_chain(
  items: list,
  operators: list[MultiplicationOp],
  should_eval_items: bool,
  eval_fn: Callable,
  env: Env,
) -> Lv:
  validate_chain(items, operators, "MultiplicationChain")
  def resolve_item(item):
    return eval_fn(item, env) if should_eval_items else item
  acc = resolve_item(items[0])
  for idx, multiplication_op in enumerate(operators):
    acc = MULTIPLICATION_OP_TO_EVAL_FN[multiplication_op](
      acc,
      resolve_item(items[idx + 1])
    )
  return acc

def eval_invoke_function(
  fn: Function,
  args: list[EvalExpr],
  eval_fn: Callable,
  env: Env,
) -> EvalExpr:
  if len(fn.params) != len(args):
    raise LunaInterpreterError(f'Function expected {len(fn.params)} args. Got: {len(args)}')
  scope = None
  if fn.binding_scope_state:
    binding_scope = Env(env)
    binding_scope.state = fn.binding_scope_state
    scope = Env(binding_scope)
  else:
    scope = Env(env)
  for param, arg in zip(fn.params, args):
    scope.state.set(param, eval_fn(arg, env))
  try:
    return eval_fn(fn.body, scope)
  except ReturnSignal as signal:
    return signal.e
  except BreakSignal:
    raise LunaInterpreterError('Can\'t Break a loop in scope outside current Function scope.')
  except ContinueSignal:
    raise LunaInterpreterError('Can\'t Continue a loop in scope outside current Function scope.')

def eval_try_catch(
  try_expr: EvalExpr | None,
  catch_expr: EvalExpr | None,
  eval_fn: Callable,
  env: Env,
) -> EvalExpr:
  if try_expr is not None:
    try:
      return eval_fn(try_expr, env)
    except LunaRuntimeError:
      if catch_expr is not None:
        return eval_fn(catch_expr, env)
  return luna_void
