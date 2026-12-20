# builtins_string.py

from ..eval_helpers import eval_to_string_or_throw, eval_to_blueprint_or_throw, eval_to_map_or_throw
from ..utils import mutate_exact_num_args
from common.error_handling import LunaInterpreterError
from ..expressions import BuiltinFunction
from ..LunaBlueprint import LunaBlueprint
from ..LunaVoid import LunaVoid
from ..LunaUnit import LunaUnit

def builtin_blueprint(eval_fn, env, args):
  mutate_exact_num_args(args, 3, "blueprint")
  name = eval_to_string_or_throw(args[0], eval_fn, env, "blueprint arg 1 (name)")
  parent = None if args[1] is None else eval_fn(args[1], env)
  if (
    parent is not None
    and not isinstance(parent, LunaVoid)
    and not isinstance(parent, LunaBlueprint)
  ):
    raise LunaInterpreterError(f'blueprint args 2 (parent) must be void or Blueprint, got: {parent}')
  props = eval_to_map_or_throw(args[2], eval_fn, env, "blueprint arg 3 (props)")
  return LunaBlueprint(name, parent, props)

def builtin_luna_isinstance(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "isinstance")
  a = eval_fn(args[0], env)
  if isinstance(a, LunaUnit):
    a = a.blueprint
  elif not isinstance(a, LunaBlueprint):
    raise LunaInterpreterError(f'isinstance arg 1 (candidate) must be a Unit or Blueprint, got: {a}')
  b = eval_to_blueprint_or_throw(args[1], eval_fn, env, "isinstance arg 2 (blueprint)")
  return a.luna_isinstance(b)

builtins_unit = (
  ("blueprint", BuiltinFunction(builtin_blueprint)),
  ("isinstance", BuiltinFunction(builtin_luna_isinstance)),
)
