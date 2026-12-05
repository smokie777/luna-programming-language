# create_default_env.py

from .Env import Env
from .builtins.index import builtins

def create_default_env():
  env = Env()
  for k, v in builtins:
    env.state.set(k, v)
  return env
