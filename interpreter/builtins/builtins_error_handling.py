# builtins_error_handling.py

from ..utils import mutate_exact_num_args
from ..eval_helpers import eval_to_string_or_throw
from ..equals import luna_equals
from common.error_handling import LunaRuntimeError, LunaTestError, LunaCustomError
from ..expressions import BuiltinFunction
from ..LunaVoid import luna_void

def builtin_throw(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "throw")
  error_message = eval_to_string_or_throw(args[0], eval_fn, env, "throw arg 1 (error message)")
  raise LunaCustomError(error_message)

def builtin_trycatch(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "trycatch")
  if args[0] is not None:
    try:
      return eval_fn(args[0], env)
    except LunaRuntimeError:
      if args[1] is not None:
        return eval_fn(args[1], env)
  return luna_void

def builtin_test(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "test")
  actual = eval_fn(args[0], env)
  expected = True if args[1] is None else eval_fn(args[1], env)
  description = "" if args[2] is None else (
    eval_to_string_or_throw(args[2], eval_fn, env, "test arg 3 (description)")
  )
  if not luna_equals(actual, expected):
    description = f'\nDescription: {description}\n' if description else ""
    raise LunaTestError(f'{description}Result: {actual} != {expected}')
  return True

def builtin_testthrows(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "testthrows")
  description = "" if args[1] is None else (
    eval_to_string_or_throw(args[1], eval_fn, env, "testthrows arg 2 (description)")
  )
  try:
    eval_fn(args[0], env)
    description = f'\nDescription: {description}\n' if description else ""
    raise LunaTestError(f'{description}Result: did not error as expected')
  except Exception:
    pass
  return True

builtins_error_handling = (
  ("throw", BuiltinFunction(builtin_throw)),
  ("trycatch", BuiltinFunction(builtin_trycatch)),
  ("test", BuiltinFunction(builtin_test)),
  ("testthrows", BuiltinFunction(builtin_testthrows)),
)
