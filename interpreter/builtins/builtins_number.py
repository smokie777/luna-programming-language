# builtins_number.py

from ..eval_helpers import eval_to_list_or_throw, eval_to_number_or_throw, eval_to_int_or_throw 
from ..utils import mutate_exact_num_args
from ..expressions import BuiltinFunction
from ..inequality import luna_gt, luna_lt
from ..LunaVoid import luna_void

def builtin_max(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "max")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "max arg 1 (candidate)")
  if len(l) == 0:
    return luna_void
  max = None
  for i in l:
    if max is None:
      max = i
    if luna_gt(i, max):
      max = i
  return max

def builtin_min(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "min")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "min arg 1 (candidate)")
  if len(l) == 0:
    return luna_void
  min = None
  for i in l:
    if min is None:
      min = i
    if luna_lt(i, min):
      min = i
  return min

def builtin_round(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "round")
  num = eval_to_number_or_throw(args[0], eval_fn, env, "round arg 1 (candidate)")
  if args[1] is None:
    return int(num)
  round_digits = eval_to_int_or_throw(args[1], eval_fn, env, "round arg 2 (round digits)")
  if round_digits <= 0:
    return int(num)
  return round(num, round_digits)

builtins_number = (
  ("max", BuiltinFunction(builtin_max)),
  ("min", BuiltinFunction(builtin_min)),
  ("round", BuiltinFunction(builtin_round)),
)
