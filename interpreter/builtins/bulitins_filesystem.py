# bulitins_filesystem.py

from ..utils import mutate_exact_num_args
from ..expressions import BuiltinFunction
from common.luna_filesystem import luna_readfile, luna_writefile, get_abs_path
from ..eval_helpers import eval_to_string_or_throw

def builtin_readfile(eval_fn, env, args):
  mutate_exact_num_args(args, 1, "readfile")
  rel_path = eval_to_string_or_throw(args[0], eval_fn, env, "readfile arg 1 (relative path)")
  return luna_readfile(get_abs_path(rel_path, env.base_path, False))

def builtin_writefile(eval_fn, env, args):
  mutate_exact_num_args(args, 2, "writefile")
  rel_path = eval_to_string_or_throw(args[0], eval_fn, env, "writefile arg 1 (relative path)")
  write_text = eval_to_string_or_throw(args[1], eval_fn, env, "writefile arg 2 (text to write)")
  return luna_writefile(get_abs_path(rel_path, env.base_path, False), write_text)

builtins_filesystem = (
  ("readfile", BuiltinFunction(builtin_readfile)),
  ("writefile", BuiltinFunction(builtin_writefile)),
)
