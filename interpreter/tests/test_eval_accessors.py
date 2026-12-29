# test_eval_accessors.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..equals import luna_equals
from ..LunaMap import LunaMap
import pytest

def assert_get_accessor(path, expected):
  result = luna_eval(Program([
    AccessorSet(["my_bool"], True),
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_str"], "foo"),
    AccessorSet(["my_list"], [1, ["nested"]]),
    AccessorSet(["my_map"], LunaMap([["k1", "v1"], [["k2"], ["v2"]]])),
    AccessorGet(path)
  ]))
  assert luna_equals(result, expected)

def test_get_accessor():
  assert_get_accessor(["my_bool"], True)
  assert_get_accessor("my_num", 3)
  assert_get_accessor(["my_num"], 3)
  assert_get_accessor(["my_str"], "foo")
  assert_get_accessor(["my_str", -9], "f")
  assert_get_accessor(["my_str", 0], "f")
  assert_get_accessor(["my_str", 1], "o")
  assert_get_accessor(["my_str", 9], "o")
  assert_get_accessor(["my_list"], [1, ["nested"]])
  assert_get_accessor(["my_list", -9], 1)
  assert_get_accessor(["my_list", 0], 1)
  assert_get_accessor(["my_list", 1], ["nested"])
  assert_get_accessor(["my_list", 9], ["nested"])
  assert_get_accessor(["my_map"], LunaMap([["k1", "v1"], [["k2"], ["v2"]]]))
  assert_get_accessor(["my_map", "k1"], "v1")
  assert_get_accessor(["my_map", ["k2"]], ["v2"])
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["l"], ""),
      AccessorGet(["l", 0])
    ]))
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["l"], []),
      AccessorGet(["l", 0])
    ]))
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["l"], [1]),
      AccessorGet(["l", 0, 0])
    ]))

def assert_set_accessor(path, new_value, expected):
  result = luna_eval(Program([
    AccessorSet(["my_bool"], True),
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_str"], "foo"),
    AccessorSet(["my_list"], [1, ["nested"]]),
    AccessorSet(["my_map"], LunaMap([["k1", "v1"], [["k2"], ["v2"]]])),
    AccessorSet(path, new_value),
    AccessorGet(path if isinstance(path, str) else path[:1])
  ]))
  assert luna_equals(result, expected)

def test_set_accessor():
  assert_set_accessor(["my_bool"], False, False)
  assert_set_accessor(["new_bool"], False, False)
  assert_set_accessor("my_num", 4, 4)
  assert_set_accessor(["my_num"], 4, 4)
  assert_set_accessor(["new_num"], 4, 4)
  assert_set_accessor(["my_str"], "bar", "bar")
  assert_set_accessor(["new_str"], "xxx", "xxx")
  assert_set_accessor(["my_list"], [], [])
  assert_set_accessor(["new_list"], [1], [1])
  assert_set_accessor(["my_list", -9], 99, [99, ["nested"]])
  assert_set_accessor(["my_list", 0], 99, [99, ["nested"]])
  assert_set_accessor(["my_list", 1], 99, [1, 99])
  assert_set_accessor(["my_list", 9], 99, [1, 99])
  assert_set_accessor(["my_map"], LunaMap(), LunaMap())
  assert_set_accessor(["new_map"], LunaMap([["a", "b"]]), LunaMap([["a", "b"]]))
  assert_set_accessor(["my_map", "k1"], "x1", LunaMap([["k1", "x1"], [["k2"], ["v2"]]]))
  assert_set_accessor(["my_map", ["k2"]], ["xxx"], LunaMap([["k1", "v1"], [["k2"], ["xxx"]]]))
  assert_set_accessor(["my_map", "new_key"], "new_value", LunaMap([["k1", "v1"], [["k2"], ["v2"]], ["new_key", "new_value"]]))
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["l"], []),
      AccessorSet(["l", 0], "g")
    ]))
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["s"], "d"),
      AccessorSet(["s", 0], "z")
    ]))
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet(["l"], [1]),
      AccessorGet(["l", 0, 0], "g")
    ]))

def test_accessor_get_between_scopes():
  result = luna_eval(Program([
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_func"], Function([], Program([AccessorGet(["my_num"])]))),
    Invoke(AccessorGet(["my_func"]), []),
  ]))
  assert luna_equals(result, 3)

def test_accessor_set_between_scopes():
  result = luna_eval(Program([
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_func"], Function([], Program([AccessorSet(["my_num"], 4)]))),
    Invoke(AccessorGet(["my_func"]), []),
    AccessorGet(["my_num"])
  ]))
  assert luna_equals(result, 3)
  result = luna_eval(Program([
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_func"], Function([], Program([AccessorSet(["my_num"], 4, True)]))),
    Invoke(AccessorGet(["my_func"]), []),
    AccessorGet(["my_num"])
  ]))
  assert luna_equals(result, 4)
  result = luna_eval(Program([
    AccessorSet(["my_num"], 3),
    AccessorSet(["my_func"], Function([], Program([
      AccessorSet(["my_num"], 4),
      AccessorGet(["my_num"])
    ]))),
    Invoke(AccessorGet(["my_func"]), []),
  ]))
  assert luna_equals(result, 4)

def test_accessor_set_return_value():
  result = luna_eval(Program([
    AccessorSet(["my_num"], 3),
  ]))
  assert result == 3

def test_accessor_eval_path_steps_once():
  get_key = Function(
    [],
    Program([
      AccessorSet("n", Sum([AccessorGet("n"), 1]), True),
      "x"
    ])
  )
  result = luna_eval(Program([
    AccessorSet("n", 0),
    AccessorSet("x", [42]),
    AccessorSet("get_key", get_key),
    AccessorGet([Invoke(AccessorGet("get_key"), []), 0]),
    AccessorGet("n"),
  ]))
  assert result == 1
