# eval.py

from .expressions import *
from .signals import BreakSignal, ReturnSignal, ContinueSignal
from .typeutils import luna_to_boolean
from .utils import mutate_exact_num_args
from common.error_handling import LunaInterpreterError, LunaError
from .Env import Env
from .interpreter_types import EvalExpr
from .equals import luna_equals
from .accessors import luna_accessor_get, luna_accessor_set, luna_import
from .LunaMap import LunaMap
from .LunaBlueprint import LunaBlueprint
from .LunaUnit import LunaUnit
from .arithmetic import luna_power, luna_inverse
from typing import overload
from .LunaVoid import LunaVoid
from .eval_helpers import eval_to_map_or_throw, eval_equality_chain, eval_addition_chain, eval_multiplication_chain, eval_invoke_function, eval_try_catch
from .LunaVoid import luna_void
from pathlib import Path

# Recursively traverses AST to evaluate it.
# luna_eval may return AST nodes,
# but it should not create new ones,
# except in special circumstances:
#   - copying a Function when making a Unit with new binding scope
#   - making a new root AST during dynamic Import
@overload
def luna_eval(expr: MapExpr, env: Env | None = None) -> LunaMap: ...
@overload
def luna_eval(expr: EvalExpr, env: Env | None = None) -> EvalExpr: ...
def luna_eval(expr: EvalExpr, env: Env | None = None) -> EvalExpr:
  # env should only be None during testing.
  # in normal runtime, an Env with a valid base_path will be supplied.
  if env is None:
    env = Env(None, Path(__file__).resolve().parent)
  if env.depth > 50:
    raise LunaInterpreterError(f'Recursion depth of 50 exceeded!')

  match expr:
    case bool() | str() | int() | float() | list() | LunaMap() | LunaVoid() | LunaUnit() | Function() | BuiltinFunction() | LunaBlueprint():
      # BASE CASE:
      # - value types are already fully evaluated.
      # - invokables are to be evaluated through Invoke().
      return expr
    case ListExpr(l):
      listexpr_ret: list = [luna_eval(i, env) for i in l]
      return listexpr_ret
    case MapExpr(aa):
      return LunaMap([
        [luna_eval(k, env), luna_eval(v, env)] for k, v in aa
      ])
    case Frozen(e):
      return e
    case Program(l):
      return [luna_eval(i, env) for i in l][-1] if len(l) else False
    case Invoke(e, args):
      try:
        invokable = luna_eval(e, env)
        match invokable:
          case Function(_, _, _):
            return eval_invoke_function(invokable, args, luna_eval, env)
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
      except LunaError as err:
        err.stacktrace.append(expr.trace)
        raise
    case IfThenElse(condition, if_branch, else_branch):
      if luna_to_boolean(luna_eval(condition, env)):
        return False if if_branch is None else luna_eval(if_branch, env)
      else:
        return False if else_branch is None else luna_eval(else_branch, env)
    case Switch(condition, body):
      condition = luna_eval(condition, env)
      for c, b in body:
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
      return eval_equality_chain(items, operators, True, luna_eval, env)
    case AdditionChain(items, operators):
      return eval_addition_chain(items, operators, True, luna_eval, env)
    case MultiplicationChain(items, operators):
      return eval_multiplication_chain(items, operators, True, luna_eval, env)
    case Exponent(items):
      acc = luna_eval(items[0], env)
      for i in items[1:]:
        acc = luna_power(acc, luna_eval(i, env))
      return acc
    case ErrorCoalescing(e, coalesce_to):
      return eval_try_catch(e, coalesce_to, luna_eval, env)
    case VoidCoalescing(e, coalesce_to):
      result = luna_eval(e, env)
      return luna_eval(coalesce_to, env) if luna_equals(result, luna_void) else result
    case _:
      raise LunaInterpreterError(f'can\'t evalute a non-expression: {expr}')
