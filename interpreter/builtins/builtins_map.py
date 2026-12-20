# builtins_map.py

from ..eval_helpers import eval_to_map_or_throw
from ..utils import mutate_exact_num_args
from ..expressions import BuiltinFunction

def builtin_keys(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "keys")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "keys arg 1 (candidate)")
  return m.keys()

def builtin_values(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "values")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "values arg 1 (candidate)")
  return m.values()

def builtin_pairs(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "pairs")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "pairs arg 1 (candidate)")
  return m.items()

def builtin_containskey(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "containskey")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "containskey arg 1 (candidate)")
  return m.containskey(eval_fn(args[1], env))

def builtin_containsvalue(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "containsvalue")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "containsvalue arg 1 (candidate)")
  return m.containsvalue(eval_fn(args[1], env))

def builtin_delete(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "delete")
  m = eval_to_map_or_throw(args[0], eval_fn, env, "delete arg 1 (candidate)")
  return m.delete(eval_fn(args[1], env))

builtins_map = (
  ("keys", BuiltinFunction(builtin_keys)),
  ("values", BuiltinFunction(builtin_values)),
  ("pairs", BuiltinFunction(builtin_pairs)),
  ("containskey", BuiltinFunction(builtin_containskey)),
  ("containsvalue", BuiltinFunction(builtin_containsvalue)),
  ("delete", BuiltinFunction(builtin_delete)),
)
