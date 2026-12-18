# test_eval_builtins_generic.py

from ..expressions import *
from .test_utils import assert_builtin_fn_call
from ..LunaMap import LunaMap
from ..LunaUnit import LunaUnit
from ..LunaBlueprint import LunaBlueprint
from ..LunaVoid import luna_void

def make_num_two_node():
  return Sum([1, 1])

def test_builtin_print(capsys):
  assert_builtin_fn_call("print", ["hello"], luna_void)
  assert capsys.readouterr().out == "hello\n"

def test_builtin_type_conversions():
  assert_builtin_fn_call("boolean", [3], True)
  assert_builtin_fn_call("number", ["3"], 3)
  assert_builtin_fn_call("string", [3], "3")
  assert_builtin_fn_call("list", [3], [3])
  assert_builtin_fn_call("boolean", [make_num_two_node()], True)
  assert_builtin_fn_call("number", [make_num_two_node()], 2)
  assert_builtin_fn_call("string", [make_num_two_node()], "2")
  assert_builtin_fn_call("list", [make_num_two_node()], [2])

def test_builtin_size():
  assert_builtin_fn_call("size", [[1,2]], 2)
  assert_builtin_fn_call(
    "size",
    [LunaMap([["k1", "v1"], ["k2", "v2"]])],
    2
  )
  assert_builtin_fn_call("size", [True], 1)
  assert_builtin_fn_call("size", [False], 0)
  assert_builtin_fn_call("size", ["flow"], 4)
  assert_builtin_fn_call("size", [""], 0)
  assert_builtin_fn_call("size", [3], 3)
  assert_builtin_fn_call("size", [3.4], 3.4)
  assert_builtin_fn_call("size", [0], 0)

def test_builtin_typecheckers():
  # positive cases
  assert_builtin_fn_call("isboolean", [True], True)
  assert_builtin_fn_call("isboolean", [False], True)
  assert_builtin_fn_call("isstring", [""], True)
  assert_builtin_fn_call("isstring", ["a"], True)
  assert_builtin_fn_call("isnumber", [0], True)
  assert_builtin_fn_call("isnumber", [1], True)
  assert_builtin_fn_call("isnumber", [0.0], True)
  assert_builtin_fn_call("isnumber", [1.1], True)
  assert_builtin_fn_call("islist", [[]], True)
  assert_builtin_fn_call("islist", [[1]], True)
  # negative cases
  assert_builtin_fn_call("isboolean", [1], False)
  assert_builtin_fn_call("isboolean", [0], False)
  assert_builtin_fn_call("isboolean", [[]], False)
  assert_builtin_fn_call("isboolean", [""], False)
  assert_builtin_fn_call("isstring", [1], False)
  assert_builtin_fn_call("isnumber", [True], False)
  assert_builtin_fn_call("isnumber", [False], False)
  assert_builtin_fn_call("isnumber", [""], False)
  assert_builtin_fn_call("islist", [""], False)

def test_builtin_type():
  bug_blueprint = LunaBlueprint("bug", luna_void, LunaMap([
    ["type", "insect"], ["species", "unset"]
  ]))
  bug_unit = LunaUnit(LunaMap(), bug_blueprint)
  assert_builtin_fn_call("type", ["a"], "string")
  assert_builtin_fn_call("type", [True], "boolean")
  assert_builtin_fn_call("type", [3], "number")
  assert_builtin_fn_call("type", [3.3], "number")
  assert_builtin_fn_call("type", [[1,2]], "list")
  assert_builtin_fn_call("type", [LunaMap()], "map")
  assert_builtin_fn_call("type", [bug_blueprint], "blueprint")
  assert_builtin_fn_call("type", [bug_unit], "unit")
  assert_builtin_fn_call("type", [luna_void], "void")
  assert_builtin_fn_call("type", [Function([], Program([]))], "function")
  assert_builtin_fn_call("type", [AccessorGet("type")], "builtinfunction")
  assert_builtin_fn_call("type", [Frozen(ListExpr([1,2]))], "ast")
