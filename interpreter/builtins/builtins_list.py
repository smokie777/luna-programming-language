# builtins_list.py

from ..eval_helpers import eval_to_list_or_throw, eval_to_function_or_throw, eval_to_int_or_throw, eval_equality_chain, eval_addition_chain, eval_multiplication_chain, eval_invoke_function
from ..typeutils import luna_to_boolean
from ..utils import clamp, mutate_exact_num_args
from ..expressions import BuiltinFunction
from ..operators import EqualityOp, AdditionOp, MultiplicationOp
from ..LunaVoid import luna_void

def builtin_lmap(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "lmap")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "lmap arg 1 (candidate)")
  fn = eval_to_function_or_throw(args[1], eval_fn, env, "lmap arg 2 (callback)")
  return [eval_invoke_function(fn, [i], eval_fn, env) for i in l]

def builtin_filter(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "filter")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "filter arg 1 (candidate)")
  fn = eval_to_function_or_throw(args[1], eval_fn, env, "filter arg 2 (callback)")
  return [i for i in l if luna_to_boolean(eval_invoke_function(fn, [i], eval_fn, env))]

def builtin_insert(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "insert")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "insert arg 1 (candidate)")
  v = eval_fn(args[1], env)
  if args[2] is None:
    l.append(v)
  else:
    idx = eval_to_int_or_throw(args[2], eval_fn, env, "insert arg 3 (index)")
    l.insert(clamp(idx, 0, len(l)), v)
  return v

def builtin_pop(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "pop")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "pop arg 1 (candidate)")
  if len(l) == 0:
    return luna_void
  if args[1] is None:
    return l.pop()
  idx = eval_to_int_or_throw(args[1], eval_fn, env, "pop arg 2 (index)")
  return l.pop(clamp(idx, 0, len(l)-1))

def builtin_find(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "find")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "find arg 1 (candidate)")
  fn = eval_to_function_or_throw(args[1], eval_fn, env, "find arg 2 (callback)")
  for i in l:
    if luna_to_boolean(eval_invoke_function(fn, [i], eval_fn, env)):
      return i
  return luna_void

def builtin_findindexof(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "findindexof")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "findindexof arg 1 (candidate)")
  fn = eval_to_function_or_throw(args[1], eval_fn, env, "findindexof arg 2 (callback)")
  for index, i in enumerate(l):
    if luna_to_boolean(eval_invoke_function(fn, [i], eval_fn, env)):
      return index
  return luna_void

def builtin_sum(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "sum")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "sum arg 1")
  ops = [AdditionOp.PLUS] * (len(items) - 1)
  return eval_addition_chain(items, ops, False, eval_fn, env)

def builtin_difference(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "difference")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "difference arg 1")
  ops = [AdditionOp.MINUS] * (len(items) - 1)
  return eval_addition_chain(items, ops, False, eval_fn, env)

def builtin_product(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "product")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "product arg 1")
  ops = [MultiplicationOp.TIMES] * (len(items) - 1)
  return eval_multiplication_chain(items, ops, False, eval_fn, env)

def builtin_quotient(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "quotient")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "quotient arg 1")
  ops = [MultiplicationOp.DIVIDE] * (len(items) - 1)
  return eval_multiplication_chain(items, ops, False, eval_fn, env)

def builtin_remainderall(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "remainderall")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "remainderall arg 1")
  ops = [MultiplicationOp.PERCENT] * (len(items) - 1)
  return eval_multiplication_chain(items, ops, False, eval_fn, env)

def builtin_lt(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "lt")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "lt arg 1")
  ops = [EqualityOp.LT] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_lte(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "lte")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "lte arg 1")
  ops = [EqualityOp.LTE] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_gt(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "gt")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "gt arg 1")
  ops = [EqualityOp.GT] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_gte(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "gte")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "gte arg 1")
  ops = [EqualityOp.GTE] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_equals(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "equals")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "equals arg 1")
  ops = [EqualityOp.EQUALS] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_notequals(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "notequals")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "notequals arg 1")
  ops = [EqualityOp.NOTEQUALS] * (len(items) - 1)
  return eval_equality_chain(items, ops, False, eval_fn, env)

def builtin_all(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "all")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "all arg 1")
  return all(luna_to_boolean(i) for i in items)

def builtin_some(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "some")
  items = eval_to_list_or_throw(args[0], eval_fn, env, "some arg 1")
  return any(luna_to_boolean(i) for i in items)

builtins_list = (
  ("lmap", BuiltinFunction(builtin_lmap)),
  ("filter", BuiltinFunction(builtin_filter)),
  ("insert", BuiltinFunction(builtin_insert)),
  ("pop", BuiltinFunction(builtin_pop)),
  ("find", BuiltinFunction(builtin_find)),
  ("findindexof", BuiltinFunction(builtin_findindexof)),
  ("sum", BuiltinFunction(builtin_sum)),
  ("difference", BuiltinFunction(builtin_difference)),
  ("product", BuiltinFunction(builtin_product)),
  ("quotient", BuiltinFunction(builtin_quotient)),
  ("remainder", BuiltinFunction(builtin_remainderall)),
  ("lt", BuiltinFunction(builtin_lt)),
  ("lte", BuiltinFunction(builtin_lte)),
  ("gt", BuiltinFunction(builtin_gt)),
  ("gte", BuiltinFunction(builtin_gte)),
  ("equals", BuiltinFunction(builtin_equals)),
  ("notequals", BuiltinFunction(builtin_notequals)),
  ("all", BuiltinFunction(builtin_all)),
  ("some", BuiltinFunction(builtin_some)),
)
