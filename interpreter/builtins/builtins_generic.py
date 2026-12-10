# builtins_generic.py

from ..interpreter_types import LunaUnit, LunaVoid
from ..typeutils import luna_to_boolean, luna_to_string, luna_to_number, luna_to_list
from ..utils import mutate_exact_num_args, luna_throw, clamp
from ..eval_helpers import eval_to_int_or_throw, eval_to_string_or_throw
from ..equals import luna_equals
from common.error_handling import LunaRuntimeError, LunaTestError
from ..LunaMap import LunaMap
from ..adapters import python_to_luna_value, luna_to_json_value
from ..expressions import Function, BuiltinFunction
from ..LunaVoid import luna_void
from ..LunaBlueprint import LunaBlueprint
import requests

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
  return "unknown"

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
  luna_throw(f'incompatible input for builtin size(): {item}')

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
      for item in collection:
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

def builtin_error(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "error")
  error_message = eval_to_string_or_throw(args[0], eval_fn, env, "error arg 1")
  raise LunaRuntimeError(error_message)

def builtin_test(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "test")
  expected = eval_fn(args[0], env)
  actual = eval_fn(args[1], env)
  if not luna_equals(expected, actual):
    raise LunaTestError(f'{expected} != {actual}')
  return True

def builtin_httpget(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "httpget")
  url = eval_to_string_or_throw(args[0], eval_fn, env, "httpget arg 0")
  timeout = 7 if args[1] is None else eval_to_int_or_throw(args[1], eval_fn, env, "httpget arg 1")
  if timeout <= 0:
    raise LunaRuntimeError("httpget timeout must be > 0, if provided.")
  response = requests.get(url, timeout=timeout)
  ret = LunaMap()
  ret.set('status_code', python_to_luna_value(response.status_code))
  ret.set('headers', python_to_luna_value(response.headers))
  ret.set('payload', python_to_luna_value(response.json()) if response.status_code == 200 else LunaMap())
  return ret

def builtin_httppost(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "httppost")
  url = eval_to_string_or_throw(args[0], eval_fn, env, "httppost arg 0")
  body = luna_to_json_value(eval_fn(args[1], env))
  timeout = 7 if args[2] is None else eval_to_int_or_throw(args[2], eval_fn, env, "httpget arg 2")
  if timeout <= 0:
    raise LunaRuntimeError("httpget timeout must be > 0, if provided.")
  response = requests.post(
    url,
    json=body, # the python dict is automatically serialized and encoded by requests
    timeout=timeout,
  )
  ret = LunaMap()
  ret.set('status_code', python_to_luna_value(response.status_code))
  ret.set('headers', python_to_luna_value(response.headers))
  ret.set('payload', python_to_luna_value(response.json()) if response.status_code == 200 else LunaMap())
  return ret

builtins_generic = [
  ("print", BuiltinFunction(builtin_print)),
  ("type", BuiltinFunction(builtin_type)),
  ("test", BuiltinFunction(builtin_test)),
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
  ("httpget", BuiltinFunction(builtin_httpget)),
  ("httppost", BuiltinFunction(builtin_httppost)),
]
