# test_eval_imports.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..Env import Env
from pathlib import Path
import pytest

base_path = Path(__file__).resolve().parent

def test_basic_import():
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("import_test_file", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

  with pytest.raises(Exception):
    env = Env(None, base_path)
    luna_eval(Program([
      Import("nonexistent_file", ["increment"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

  with pytest.raises(Exception):
    env = Env(None, base_path)
    luna_eval(Program([
      Import("nonexistent_file", ["nonexistent_accessor"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

  with pytest.raises(Exception):
    env = Env(None, base_path)
    luna_eval(Program([
      # can't import from non-luna file
      Import("test_eval_imports.py", ["test_basic_import"]),
      AccessorSet(["my_num"], 3),
      AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
    ]), env)

def test_import_from_subdir():
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("import_test_dir/import_test_file_2", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

def test_import_from_parent_dir():
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("../import_test_file_3", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4


def test_import_overwrites_existing_var():
  env = Env(None, base_path)
  result = luna_eval(Program([
    AccessorSet("increment", "not_a_function"),
    Import("../import_test_file_3", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

def test_import_multiple_items():
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("import_test_file", ["increment", "add_three"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")])),
    AccessorSet("my_num", Invoke(AccessorGet("add_three"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 7

def test_import_chain():
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("import_test_file_4", ["increment"]),
    AccessorSet(["my_num"], 3),
    AccessorSet("my_num", Invoke(AccessorGet("increment"), [AccessorGet("my_num")]))
  ]), env)
  assert result == 4

def test_import_cache(capsys):
  env = Env(None, base_path)
  result = luna_eval(Program([
    Import("import_test_dir/import_test_file_diamond_top", ["a"]),
    AccessorGet("a")
  ]), env)
  assert result == 1
  captured = capsys.readouterr()
  assert captured.out.split('\n').count('beep') == 1
