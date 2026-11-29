# builtins_generic.py

from .luna_types import LvMap
from .typeutils import luna_to_boolean, luna_to_string, luna_to_number, luna_to_list
from .utils import mutate_exact_num_args, luna_throw, clamp
from .expressions import BuiltinFunction
from .eval_helpers import eval_to_int_or_throw, eval_to_string_or_throw
from .equals import luna_equals

def builtin_print(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "print")
  print(eval_fn(args[0], env))
  return True

def builtin_test(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "test")
  expected = eval_fn(args[0], env)
  actual = eval_fn(args[1], env)
  if not luna_equals(expected, actual):
    print(f'[LUNA TEST FAILED] {expected} != {actual}')
    return False
  return True

def builtin_to_boolean(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "boolean")
  return luna_to_boolean(eval_fn(args[0], env))

def builtin_to_string(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "string")
  return luna_to_string(eval_fn(args[0], env))

def builtin_to_number(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "number")
  return luna_to_number(eval_fn(args[0], env))

def builtin_to_list(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "list")
  return luna_to_list(eval_fn(args[0], env))

def builtin_size(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "size")
  collection = eval_fn(args[0], env)
  match collection:
    case list():
      return len(collection)
    case LvMap():
      return len(collection.aa)
  return 1

def builtin_get(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "get")
  collection = eval_fn(args[0], env)
  match collection:
    case list() | str():
      if len(collection) == 0:
        return False
      idx = eval_to_int_or_throw(args[1], eval_fn, env, "get arg 2")
      return collection[clamp(idx, 0, len(collection) - 1)]
    case LvMap():
      key = eval_fn(args[1], env)
      for k, v in collection.aa:
        if luna_equals(k, key):
          return v
      return False
  luna_throw(f'builtin "get" is only supported for list/str/map. Got: {collection}')

def builtin_getindexof(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "getindexof")
  collection = eval_fn(args[0], env)
  match collection:
    case list():
      v = eval_fn(args[1], env)
      for idx, item in enumerate(collection):
        if luna_equals(item, v):
          return idx
      return False
    case str():
      v = eval_to_string_or_throw(args[1], eval_fn, env, "getindexof arg 2")
      try:
        return collection.index(v)
      except:
        return False
  luna_throw(f'builtin "getindexof" is only supported for list/str. Got: {collection}')

def builtin_contains(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "contains")
  collection = eval_fn(args[0], env)
  match collection:
    case list():
      v = eval_fn(args[1], env)
      for _, item in enumerate(collection):
        if luna_equals(item, v):
          return True
      return False
    case str():
      v = eval_to_string_or_throw(args[1], eval_fn, env, "contains arg 2")
      return v in collection
  luna_throw(f'builtin "contains" is only supported for list/str. Got: {collection}')

def builtin_slice(eval_fn, env, args):
  # apparently, end_idx being exclusive results in interesting mathematical elegances.
  mutate_exact_num_args(args, 3, "slice")
  collection = eval_fn(args[0], env)
  if not isinstance(collection, list | str):
    luna_throw(f'builtin "slice" is only supported for list/str. Got: {collection}')
  start_idx = clamp(
    eval_to_int_or_throw(args[1], eval_fn, env, "slice arg 2"),
    0,
    max(0, len(collection) - 1)
  )
  end_idx = len(collection) if args[2] is None else (
    clamp(eval_to_int_or_throw(args[2], eval_fn, env, "slice arg 3"), 0, len(collection))
  )
  return collection[start_idx:end_idx]

def builtin_replace(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "replace")
  collection = eval_fn(args[0], env)
  match collection:
    case list():
      v1 = eval_fn(args[1], env)
      v2 = eval_fn(args[2], env)
      for idx, item in enumerate(collection):
        if luna_equals(item, v1):
          collection[idx] = v2
      return collection
    case str():
      v1 = eval_to_string_or_throw(args[1], eval_fn, env, "replace arg 2")
      v2 = eval_to_string_or_throw(args[2], eval_fn, env, "replace arg 3")
      return collection.replace(v1, v2)
  luna_throw(f'builtin "replace" is only supported for list/str. Got: {collection}')

def builtin_set(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "set")
  collection = eval_fn(args[0], env)
  match collection:
    case LvMap():
      key = eval_fn(args[1], env)
      value = eval_fn(args[2], env)
      for i in range(len(collection.aa)):
        if luna_equals(collection.aa[i][0], key):
          collection.aa[i][1] = value
          return value
      collection.aa.append([key, value])
      return value
    case list():
      if len(collection) == 0:
        return False
      idx = eval_to_int_or_throw(args[1], eval_fn, env, "set arg 2")
      value = eval_fn(args[2], env)
      collection[clamp(idx, 0, len(collection) - 1)] = value
      return value
  luna_throw(f'builtin "set" is only supported for map/list. Got: {collection}')
      
builtins_generic = {
  "print": BuiltinFunction(builtin_print),
  "boolean": BuiltinFunction(builtin_to_boolean),
  "string": BuiltinFunction(builtin_to_string),
  "number": BuiltinFunction(builtin_to_number),
  "list": BuiltinFunction(builtin_to_list),
  "get": BuiltinFunction(builtin_get),
  "set": BuiltinFunction(builtin_set),
  "size": BuiltinFunction(builtin_size),
  "test": BuiltinFunction(builtin_test),
  "get": BuiltinFunction(builtin_get),
  "getindexof": BuiltinFunction(builtin_getindexof),
  "contains": BuiltinFunction(builtin_contains),
  "slice": BuiltinFunction(builtin_slice),
  "replace": BuiltinFunction(builtin_replace),
}
