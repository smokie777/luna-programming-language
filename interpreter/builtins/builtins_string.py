# builtins_string.py

from ..eval_helpers import eval_to_string_or_throw
from ..utils import mutate_exact_num_args
from ..expressions import BuiltinFunction

def builtin_trim(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "trim")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "trim arg 1 (candidate)")
  return s.strip()

def builtin_trimleft(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "trimleft")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "trimleft arg 1 (candidate)")
  return s.lstrip()

def builtin_trimright(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "trimright")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "trimright arg 1 (candidate)")
  return s.rstrip()

def builtin_uppercase(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "uppercase")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "uppercase arg 1 (candidate)")
  return s.upper()

def builtin_lowercase(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "lowercase")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "lowercase arg 1 (candidate)")
  return s.lower()

builtins_string = [
  ("trim", BuiltinFunction(builtin_trim)),
  ("trimleft", BuiltinFunction(builtin_trimleft)),
  ("trimright", BuiltinFunction(builtin_trimright)),
  ("uppercase", BuiltinFunction(builtin_uppercase)),
  ("lowercase", BuiltinFunction(builtin_lowercase)),
]
