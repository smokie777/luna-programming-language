# create_default_env.py

from .Env import Env
from .builtins.index import builtins
from pathlib import Path

# create a fresh top-level env (scope) and populate it with builtins
# luna library functions are not added here,
# as they require everything to be working before they can be added.
def create_default_env(base_path: Path):
  env = Env(None, base_path)
  for k, v in builtins:
    env.state.set(k, v)
  return env
