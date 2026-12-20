# test_eval_imports.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..equals import luna_equals
from ..LunaMap import LunaMap
from ..create_default_env import create_default_env
from pathlib import Path
import pytest

def test_basic_import():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    Import("import_test_file", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

  with pytest.raises(Exception):
    env = create_default_env(Path(__file__).resolve().parent)
    luna_eval(Program([
      Import("nonexistent_file", ["increment"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

  with pytest.raises(Exception):
    env = create_default_env(Path(__file__).resolve().parent)
    luna_eval(Program([
      Import("nonexistent_file", ["nonexistent_accessor"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

  with pytest.raises(Exception):
    env = create_default_env(Path(__file__).resolve().parent)
    luna_eval(Program([
      # can't import from non-luna file
      Import("test_eval_imports.py", ["test_basic_import"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

def test_import_from_subdir():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    Import("import_test_dir/import_test_file_2", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

def test_import_from_parent_dir():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    Import("../import_test_file_3", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4


def test_import_overwrites_existing_var():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    AccessorSet("increment", "not_a_function"),
    Import("../import_test_file_3", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

def test_import_multiple_items():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    Import("import_test_file", ["increment", "add_three"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")])),
    AccessorSet("my_num", Invoke(AccessorGet("add_three"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 7

def test_import_chain():
  env = create_default_env(Path(__file__).resolve().parent)
  result = luna_eval(Program([
    Import("import_test_file_4", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4
