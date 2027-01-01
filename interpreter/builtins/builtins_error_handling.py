# builtins_error_handling.py

from ..utils import mutate_exact_num_args
from ..eval_helpers import eval_to_string_or_throw, eval_try_catch
from ..equals import luna_equals
from common.error_handling import LunaTestError, LunaCustomError
from ..expressions import BuiltinFunction
from ..LunaVoid import luna_void

def builtin_throw(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "throw")
  error_message = eval_to_string_or_throw(args[0], eval_fn, env, "throw arg 1 (error message)")
  raise LunaCustomError(error_message)

def builtin_trycatch(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "trycatch")
  return eval_try_catch(args[0], args[1], eval_fn, env)

def builtin_test(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "test")
  actual = eval_fn(args[0], env)
  expected = True if args[1] is None else eval_fn(args[1], env)
  description = "" if args[2] is None else (
    eval_to_string_or_throw(args[2], eval_fn, env, "test arg 3 (description)")
  )
  if not luna_equals(actual, expected):
    description = f'{description}\n' if description else ""
    raise LunaTestError(f'{description}Expected: {expected}\nActual: {actual}')
  return luna_void

def builtin_testthrows(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "testthrows")
  description = "" if args[1] is None else (
    eval_to_string_or_throw(args[1], eval_fn, env, "testthrows arg 2 (description)")
  )
  try:
    eval_fn(args[0], env)
    description = f'{description}\n' if description else ""
  except Exception:
    return luna_void
  raise LunaTestError(f'{description}Result: did not error as expected')

builtins_error_handling = (
  ("throw", BuiltinFunction(builtin_throw)),
  ("trycatch", BuiltinFunction(builtin_trycatch)),
  ("test", BuiltinFunction(builtin_test)),
  ("testthrows", BuiltinFunction(builtin_testthrows)),
)
