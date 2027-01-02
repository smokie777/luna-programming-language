# builtins_generic.py

from ..interpreter_types import LunaUnit, LunaVoid, Expression
from ..typeutils import luna_to_boolean, luna_to_string, luna_to_number, luna_to_list
from ..utils import mutate_exact_num_args, clamp
from ..eval_helpers import eval_to_int_or_throw, eval_to_string_or_throw, eval_to_list_or_throw
from ..equals import luna_equals
from common.error_handling import LunaInterpreterError
from ..LunaMap import LunaMap
from ..expressions import Function, BuiltinFunction
from ..LunaVoid import luna_void
from ..LunaBlueprint import LunaBlueprint
from ..adapters import luna_to_json_value, python_to_luna_value
import json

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

def builtin_istype(eval_fn, env, args) -> bool:
  mutate_exact_num_args(args, 2, "type")
  item = eval_fn(args[0], env)
  t = eval_to_string_or_throw(args[1], eval_fn, env, "istype arg 2 (type)")
  match item:
    case str():
      return True if t == "string" else False
    case bool():
      return True if t == "boolean" else False
    case int() | float():
      return True if t == "number" else False
    case list():
      return True if t == "list" else False
    case LunaMap():
      return True if t == "map" else False
    case LunaBlueprint():
      return True if t == "blueprint" else False
    case LunaUnit():
      return True if t == "unit" else False
    case LunaVoid():
      return True if t == "void" else False
    case Function():
      return True if t == "function" else False
    case BuiltinFunction():
      return True if t == "builtinfunction" else False
    case Expression():
      return True if t == "ast" else False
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

def builtin_size(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "size")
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
      return luna_void
    case str():
      v = eval_to_string_or_throw(args[1], eval_fn, env, "getindexof arg 2 (target)")
      try:
        return collection.index(v)
      except Exception:
        return luna_void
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

def builtin_split(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "split")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "split arg 1 (string)")
  sep = "" if args[1] is None else (
    eval_to_string_or_throw(args[1], eval_fn, env, "split arg 2 (separator)")
  )
  if sep == "":
    return luna_to_list(s)
  ret = [i for i in s.split(sep) if i != ""]
  return ret

def builtin_join(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "join")
  l = eval_to_list_or_throw(args[0], eval_fn, env, "join arg 1 (list)")
  sep = "" if args[1] is None else (
    eval_to_string_or_throw(args[1], eval_fn, env, "join arg 2 (separator)")
  )
  return sep.join([luna_to_string(i) for i in l])

def builtin_jsonparse(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "jsonparse")
  s = eval_to_string_or_throw(args[0], eval_fn, env, "jsonparse arg 1 (json string)")
  try:
    python_json = json.loads(s)
  except:
    raise LunaInterpreterError('failed to parse json string')
  return python_to_luna_value(python_json)

def builtin_jsonstringify(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "jsonstringify")
  luna_json = eval_fn(args[0], env)
  python_json = luna_to_json_value(luna_json)
  return json.dumps(python_json)

builtins_generic = (
  ("print", BuiltinFunction(builtin_print)),
  ("type", BuiltinFunction(builtin_type)),
  ("istype", BuiltinFunction(builtin_istype)),
  ("boolean", BuiltinFunction(builtin_to_boolean)),
  ("string", BuiltinFunction(builtin_to_string)),
  ("number", BuiltinFunction(builtin_to_number)),
  ("list", BuiltinFunction(builtin_to_list)),
  ("size", BuiltinFunction(builtin_size)),
  ("getindexof", BuiltinFunction(builtin_getindexof)),
  ("contains", BuiltinFunction(builtin_contains)),
  ("slice", BuiltinFunction(builtin_slice)),
  ("replace", BuiltinFunction(builtin_replace)),
  ("split", BuiltinFunction(builtin_split)),
  ("join", BuiltinFunction(builtin_join)),
  ("jsonparse", BuiltinFunction(builtin_jsonparse)),
  ("jsonstringify", BuiltinFunction(builtin_jsonstringify)),
)
