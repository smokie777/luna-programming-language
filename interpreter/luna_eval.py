# eval.py

from .expressions import *
from .typeutils import luna_to_boolean
from .utils import mutate_exact_num_args
from common.error_handling import LunaInterpreterError
from .Env import Env
from .create_default_env import create_default_env
from .interpreter_types import EvalExpr
from .equals import luna_equals
from common.mappings import EQUALITY_OP_TO_EVAL_FN, ADDITION_OP_TO_EVAL_FN, MULTIPLICATION_OP_TO_EVAL_FN
from .accessors import luna_accessor_get, luna_accessor_set, luna_import
from .LunaMap import LunaMap
from .LunaBlueprint import LunaBlueprint
from .LunaUnit import LunaUnit
from .arithmetic import luna_power, luna_inverse
from typing import overload
from .LunaVoid import LunaVoid
from .eval_helpers import eval_to_map_or_throw

# Recursively traverses AST to evaluate it.
# Each function call creates a new scope (env).
@overload
def luna_eval(expr: MapExpr, env: Env | None = None) -> LunaMap: ...
@overload
def luna_eval(expr: EvalExpr, env: Env | None = None) -> EvalExpr: ...
def luna_eval(expr: EvalExpr, env: Env | None = None) -> EvalExpr:
  if env is None:
    env = create_default_env()
  if env.depth > 50:
    raise LunaInterpreterError(f'Recursion depth of 50 exceeded!')

  match expr:
    case bool() | str() | int() | float() | list() | LunaMap() | LunaVoid() | LunaUnit() | Function() | BuiltinFunction() | LunaBlueprint():
      # BASE CASE:
      # - value types are already fully evaluated.
      # - invokables are to be evaluated through Invoke().
      return expr
    case ListExpr(l):
      ret: list = [luna_eval(i, env) for i in l]
      return ret
    case MapExpr(aa):
      return LunaMap([
        [luna_eval(k, env), luna_eval(v, env)] for k, v in aa
      ])
    case Frozen(e):
      return e
    case Program(l):
      return [luna_eval(i, env) for i in l][-1] if len(l) else False
    case Invoke(e, args):
      invokable = luna_eval(e, env)
      match invokable:
        case Function(params, body, binding_scope_state):
          if len(params) != len(args):
            raise LunaInterpreterError(f'Function expected {len(params)} args. Got: {len(args)}')
          scope = None
          if binding_scope_state:
            binding_scope = Env(env)
            binding_scope.depth = env.depth + 1
            binding_scope.state = binding_scope_state
            scope = Env(binding_scope)
            scope.depth = binding_scope.depth + 1
          else:
            scope = Env(env)
            scope.depth = env.depth + 1
          for param, arg in zip(params, args):
            scope.state.set(param, luna_eval(arg, env))
          try:
            return luna_eval(body, scope)
          except ReturnSignal as signal:
            return signal.e
          except BreakSignal:
            raise LunaInterpreterError('Can\'t Break a loop in scope outside current Function scope.')
          except ContinueSignal:
            raise LunaInterpreterError('Can\'t Continue a loop in scope outside current Function scope.')
        case BuiltinFunction(python_fn):
          return python_fn(luna_eval, env, args)
        case LunaBlueprint():
          mutate_exact_num_args(args, 1, "unit")
          args_map = LunaMap() if args[0] is None else (
            eval_to_map_or_throw(args[0], luna_eval, env, "unit arg 1 (default props)")
          )
          return LunaUnit(args_map, invokable)
        case _:
          # invoking a non-invokable simply evaluates as usual
          return luna_eval(invokable, env)
    case IfThenElse(condition, if_branch, else_branch):
      if luna_to_boolean(luna_eval(condition, env)):
        return False if if_branch is None else luna_eval(if_branch, env)
      else:
        return False if else_branch is None else luna_eval(else_branch, env)
    case Switch(condition, cases, branches):
      condition = luna_eval(condition, env)
      for c, b in zip(cases, branches):
        if (
          isinstance(c, SwitchCatchAllCase)
          or luna_equals(luna_eval(c, env), condition)
        ):
          return luna_eval(b, env)
      return False
    case Loop(iterable, iterator_varname, index_varname, body):
      iterable = luna_eval(iterable, env)
      if iterable in (False, "", 0, []):
        return False
      max_idx: int | float = 0
      match iterable:
        case str() | list():
          max_idx = len(iterable)
        case bool():
          max_idx = float("inf")
        case int() | float():
          iterable_int = int(iterable)
          if iterable_int < 0:
            raise LunaInterpreterError(f'Iterable number must be >= 0. Got: {iterable_int}')
          max_idx = iterable_int
        case _:
          raise LunaInterpreterError(f'Iterable must be int/float/str/list/bool. Got: {iterable}')
      idx = 0
      item = None
      scope = Env(env)
      scope.depth = env.depth + 1
      while idx < max_idx:
        match iterable:
          case str() | list():
            item = iterable[idx]
          case bool():
            item = True
          case int() | float():
            item = idx
        if iterator_varname is not None:
          scope.state.set(iterator_varname, item)
        if index_varname is not None:
          scope.state.set(index_varname, idx)
        try:
          luna_eval(body, scope)
        except BreakSignal:
          break
        except ContinueSignal:
          pass
        idx += 1
      return True
    case AccessorGet():
      return luna_accessor_get(luna_eval, env, expr)
    case AccessorSet():
      return luna_accessor_set(luna_eval, env, expr)
    case Import():
      return luna_import(luna_eval, env, expr)
    case Return(e):
      raise ReturnSignal(luna_eval(e, env))
    case Continue():
      raise ContinueSignal
    case Break():
      raise BreakSignal
    case Inverse(e):
      return luna_inverse(luna_eval(e, env))
    case All(items):
      return all(luna_to_boolean(luna_eval(i, env)) for i in items)
    case Some(items):
      return any(luna_to_boolean(luna_eval(i, env)) for i in items)
    case EqualityChain(items, operators):
      prev = None
      curr = luna_eval(items[0], env)
      for idx, equality_op in enumerate(operators):
        prev = curr
        curr = luna_eval(items[idx + 1], env)
        result = EQUALITY_OP_TO_EVAL_FN[equality_op](prev, curr)
        if not result:
          return False
      return True
    case AdditionChain(items, operators):
      acc = luna_eval(items[0], env)
      for idx, addition_op in enumerate(operators):
        acc = ADDITION_OP_TO_EVAL_FN[addition_op](
          acc,
          luna_eval(items[idx + 1], env)
        )
      return acc
    case MultiplicationChain(items, operators):
      acc = luna_eval(items[0], env)
      for idx, multiplication_op in enumerate(operators):
        acc = MULTIPLICATION_OP_TO_EVAL_FN[multiplication_op](
          acc,
          luna_eval(items[idx + 1], env)
        )
      return acc
    case Exponent(items):
      acc = luna_eval(items[0], env)
      for i in items[1:]:
        acc = luna_power(acc, luna_eval(i, env))
      return acc
    case _:
      raise LunaInterpreterError(f'can\'t evalute a non-expression: {expr}')
