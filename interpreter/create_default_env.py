# create_default_env.py

from .Env import Env
from .builtins_generic import builtins_generic
from .builtins_list import builtins_list
from .builtins_map import builtins_map
from .builtins_string import builtins_string
from .builtins_number import builtins_number

def create_default_env():
  env = Env()
  for l in [builtins_generic, builtins_list, builtins_string, builtins_map, builtins_number]:
    for kvp in l:
      env.state.items().append(kvp)
  return env
