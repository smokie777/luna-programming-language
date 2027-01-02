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

def test_builtin_istype():
  # positive cases
  assert_builtin_fn_call("istype", [True, 'boolean'], True)
  assert_builtin_fn_call("istype", [False, 'boolean'], True)
  assert_builtin_fn_call("istype", ["", 'string'], True)
  assert_builtin_fn_call("istype", ["a", 'string'], True)
  assert_builtin_fn_call("istype", [0, 'number'], True)
  assert_builtin_fn_call("istype", [1, 'number'], True)
  assert_builtin_fn_call("istype", [0.0, 'number'], True)
  assert_builtin_fn_call("istype", [1.1, 'number'], True)
  assert_builtin_fn_call("istype", [[], 'list'], True)
  assert_builtin_fn_call("istype", [[1], 'list'], True)
  assert_builtin_fn_call("istype", [LunaMap(), 'map'], True)
  b = LunaBlueprint("foo", luna_void, LunaMap())
  assert_builtin_fn_call("istype", [b, 'blueprint'], True)
  assert_builtin_fn_call("istype", [LunaUnit(LunaMap(), b), 'unit'], True)
  assert_builtin_fn_call("istype", [luna_void, 'void'], True)
  assert_builtin_fn_call("istype", [Function([], Program([])), 'function'], True)
  assert_builtin_fn_call("istype", [BuiltinFunction(lambda x: x), 'builtinfunction'], True)
  assert_builtin_fn_call("istype", [Frozen(ListExpr([])), 'ast'], True)
  # negative cases
  assert_builtin_fn_call("istype", [1, 'boolean'], False)
  assert_builtin_fn_call("istype", [0, 'boolean'], False)
  assert_builtin_fn_call("istype", [[], 'boolean'], False)
  assert_builtin_fn_call("istype", ["", 'boolean'], False)
  assert_builtin_fn_call("istype", [1, 'string'], False)
  assert_builtin_fn_call("istype", [True, 'number'], False)
  assert_builtin_fn_call("istype", [False, 'number'], False)
  assert_builtin_fn_call("istype", ["", 'number'], False)
  assert_builtin_fn_call("istype", ["", 'list'], False)
  assert_builtin_fn_call("istype", ["", 'map'], False)
  assert_builtin_fn_call("istype", ["", 'blueprint'], False)
  assert_builtin_fn_call("istype", ["", 'unit'], False)
  assert_builtin_fn_call("istype", ["", 'void'], False)
  assert_builtin_fn_call("istype", ["", 'function'], False)
  assert_builtin_fn_call("istype", ["", 'builtinfunction'], False)
  assert_builtin_fn_call("istype", ["", 'ast'], False)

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

def test_json_builtins():
  assert_builtin_fn_call("jsonparse", ['{"foo":[1,2]}'], LunaMap([['foo',[1,2]]]))
  assert_builtin_fn_call("jsonstringify", [LunaMap([['foo',[1,2]]])], '{"foo": [1, 2]}')

def test_builtin_split():
  assert_builtin_fn_call("split", ['abacus', 'a'], ['b', 'cus'])
  assert_builtin_fn_call("split", ['aaaaaa', 'a'], [])
  assert_builtin_fn_call("split", ['abacus', 'abacus'], [])
  assert_builtin_fn_call("split", ['abacus'], ['a','b','a','c','u','s'])
  assert_builtin_fn_call("split", ['', ''], [])
  assert_builtin_fn_call("split", [''], [])
  assert_builtin_fn_call("split", ['', 'a'], [])

def test_builtin_join():
  assert_builtin_fn_call("join", [['ab', 'cus'], 'a'], 'abacus')
  assert_builtin_fn_call("join", [['aba', 'cus'], ''], 'abacus')
  assert_builtin_fn_call("join", [['aba', 'cus']], 'abacus')
  assert_builtin_fn_call("join", [[], ''], '')
  assert_builtin_fn_call("join", [[]], '')
  assert_builtin_fn_call("join", [[], 'a'], '')
