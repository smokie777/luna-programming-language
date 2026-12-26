# builtins_generic.py

from ..interpreter_types import LunaUnit, LunaVoid, Expression
from ..typeutils import luna_to_boolean, luna_to_string, luna_to_number, luna_to_list
from ..utils import mutate_exact_num_args, clamp
from ..eval_helpers import eval_to_int_or_throw, eval_to_string_or_throw
from ..equals import luna_equals
from common.error_handling import LunaInterpreterError, LunaTestError, LunaCustomError
from ..LunaMap import LunaMap
from ..expressions import Function, BuiltinFunction
from ..LunaVoid import luna_void
from ..LunaBlueprint import LunaBlueprint

def builtin_print(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "print")
  print_result = eval_fn(args[0], env)
  match print_result:
    case str():
      print(print_result.replace("\\n", "\n"))
    case bool():
      print('true' if print_result else 'false')
    case _:
      print(print_result)
  return luna_void

def builtin_type(eval_fn, env, args) -> str:
  mutate_exact_num_args(args, 1, "type")
  item = eval_fn(args[0], env)
  match item:
    case str():
      return "string"
    case bool():
      return "boolean"
    case int() | float():
      return "number"
    case list():
      return "list"
    case LunaMap():
      return "map"
    case LunaBlueprint():
      return "blueprint"
    case LunaUnit():
      return "unit"
    case LunaVoid():
      return "void"
    case Function():
      return "function"
    case BuiltinFunction():
      return "builtinfunction"
    case Expression():
      return "ast"
  # this should be unreachable, but just in case
  raise LunaInterpreterError(f'Unknown type encountered for item: {item}')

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

def builtin_is_boolean(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "is_boolean")
  result = eval_fn(args[0], env)
  return result is True or result is False

def builtin_is_string(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "is_string")
  return isinstance(eval_fn(args[0], env), str)

def builtin_is_number(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "is_number")
  result = eval_fn(args[0], env)
  return isinstance(result, int | float) and not (result is True or result is False)

def builtin_is_list(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "is_list")
  return isinstance(eval_fn(args[0], env), list)

def builtin_size(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "size")
  item = eval_fn(args[0], env)
  match item:
    case list():
      return len(item)
    case LunaMap():
      return item.size()
    case str():
      return len(item)
    case bool():
      return 1 if item is True else 0
    case int() | float():
      return item
  raise LunaInterpreterError(f'incompatible input for builtin size(): {item}')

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
      v = eval_to_string_or_throw(args[1], eval_fn, env, "getindexof arg 2 (target)")
      try:
        return collection.index(v)
      except Exception:
        return False
  raise LunaInterpreterError(f'builtin "getindexof" is only supported for list/str. Got: {collection}')

def builtin_contains(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "contains")
  collection = eval_fn(args[0], env)
  match collection:
    case list():
      v = eval_fn(args[1], env)
      for item in collection:
        if luna_equals(item, v):
          return True
      return False
    case str():
      v = eval_to_string_or_throw(args[1], eval_fn, env, "contains arg 2 (target)")
      return v in collection
  raise LunaInterpreterError(f'builtin "contains" is only supported for list/str. Got: {collection}')

def builtin_slice(eval_fn, env, args):
  # apparently, end_idx being exclusive results in interesting mathematical elegances.
  mutate_exact_num_args(args, 3, "slice")
  collection = eval_fn(args[0], env)
  if not isinstance(collection, list | str):
    raise LunaInterpreterError(f'builtin "slice" is only supported for list/str. Got: {collection}')
  start_idx = clamp(
    eval_to_int_or_throw(args[1], eval_fn, env, "slice arg 2 (start index)"),
    0,
    max(0, len(collection) - 1)
  )
  end_idx = len(collection) if args[2] is None else (
    clamp(eval_to_int_or_throw(args[2], eval_fn, env, "slice arg 3 (end index)"), 0, len(collection))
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
      v1 = eval_to_string_or_throw(args[1], eval_fn, env, "replace arg 2 (candidate)")
      v2 = eval_to_string_or_throw(args[2], eval_fn, env, "replace arg 3 (target)")
      return collection.replace(v1, v2)
  raise LunaInterpreterError(f'builtin "replace" is only supported for list/str. Got: {collection}')

def builtin_error(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "error")
  error_message = eval_to_string_or_throw(args[0], eval_fn, env, "error arg 1 (error message)")
  raise LunaCustomError(error_message)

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

builtins_generic = (
  ("print", BuiltinFunction(builtin_print)),
  ("type", BuiltinFunction(builtin_type)),
  ("boolean", BuiltinFunction(builtin_to_boolean)),
  ("string", BuiltinFunction(builtin_to_string)),
  ("number", BuiltinFunction(builtin_to_number)),
  ("list", BuiltinFunction(builtin_to_list)),
  ("isboolean", BuiltinFunction(builtin_is_boolean)),
  ("isstring", BuiltinFunction(builtin_is_string)),
  ("isnumber", BuiltinFunction(builtin_is_number)),
  ("islist", BuiltinFunction(builtin_is_list)),
  ("size", BuiltinFunction(builtin_size)),
  ("getindexof", BuiltinFunction(builtin_getindexof)),
  ("contains", BuiltinFunction(builtin_contains)),
  ("slice", BuiltinFunction(builtin_slice)),
  ("replace", BuiltinFunction(builtin_replace)),
  ("error", BuiltinFunction(builtin_error)),
  ("test", BuiltinFunction(builtin_test)),
  ("testthrows", BuiltinFunction(builtin_testthrows)),
)
