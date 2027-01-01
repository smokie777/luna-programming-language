# test_eval_list_utils.py

from ..expressions import *
from ..luna_eval import luna_eval
from .test_utils import assert_builtin_fn_call
from ..equals import luna_equals
from ..LunaVoid import luna_void

def assert_builtin_not_mutate(builtin_name:str, builtin_args:list):
  assert luna_eval(Program([
    AccessorSet("a", [1, 2, 3]),
    Invoke(AccessorGet(builtin_name), builtin_args),
    AccessorGet("a")
  ])) == [1,2,3]

def test_list_equality():
  assert luna_equals([],[])
  assert luna_equals([1,2],[1,2])
  assert luna_equals([1,2,[3]],[1,2,[3]])
  assert luna_equals([1,2],[2,1]) == False

def test_eval_lmap():
  fn = Function(["i"], Program([Product([AccessorGet("i"), 2])]))
  assert_builtin_fn_call("lmap", [[], fn], [])
  assert_builtin_fn_call("lmap", [[1, 2, 3], fn], [2, 4, 6])
  assert_builtin_not_mutate("lmap", [AccessorGet("a"), fn])

def test_eval_filter():
  fn = Function(["i"], Program([Equals([AccessorGet("i"), 2])]))
  assert_builtin_fn_call("filter", [[], fn], [])
  assert_builtin_fn_call("filter", [[1, 2, 3], fn], [2])
  assert_builtin_not_mutate("filter", [AccessorGet("a"), fn])

def test_eval_insert():
  def create_program(insert_expr):
    return Program([AccessorSet("a", [1, 2, 3]), insert_expr, AccessorGet("a")])
  cases = [
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), ["new"]]), [1, 2, 3, ["new"]]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, 0]), [4, 1, 2, 3]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, -1]), [4, 1, 2, 3]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, -2]), [4, 1, 2, 3]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, 1]), [1, 4, 2, 3]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, 2]), [1, 2, 4, 3]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, 3]), [1, 2, 3, 4]),
    (Invoke(AccessorGet("insert"), [AccessorGet("a"), 4, 4]), [1, 2, 3, 4]),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_fn_call("insert", [[1, 2, 3], 4, 0], 4)

def test_eval_pop():
  def create_program(pop_expr):
    return Program([AccessorSet("a", [1, 2, 3]), pop_expr, AccessorGet("a")])
  cases = [
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), -2]), [2, 3]),
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), -1]), [2, 3]),
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), 0]), [2, 3]),
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), 1]), [1, 3]),
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), 2]), [1, 2]),
    (Invoke(AccessorGet("pop"), [AccessorGet("a"), 3]), [1, 2]),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_fn_call("pop", [[1, 2, 3], 1], 2)
  assert_builtin_fn_call("pop", [[]], luna_void)

def test_eval_getindexof():
  def create_program(getindexof_expr):
    return Program([AccessorSet("a", [1, 2, 3]), getindexof_expr])
  cases = [
    (Invoke(AccessorGet("getindexof"), [AccessorGet("a"), 3]), 2),
    (Invoke(AccessorGet("getindexof"), [AccessorGet("a"), 4]), luna_void),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_not_mutate("getindexof", [AccessorGet("a"), 3])

def test_eval_contains():
  def create_program(contains_expr):
    return Program([AccessorSet("a", [1, 2, 3]), contains_expr])
  cases = [
    (Invoke(AccessorGet("contains"), [AccessorGet("a"), 3]), True),
    (Invoke(AccessorGet("contains"), [AccessorGet("a"), 4]), False),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_not_mutate("contains", [AccessorGet("a"), 3])

def test_eval_find():
  def create_program(find_expr):
    return Program([AccessorSet("a", [1, 2, 3]), find_expr])
  cases = [
    (Invoke(AccessorGet("find"), [AccessorGet("a"), Function(["i"], Program([Equals([AccessorGet("i"), 2])]))]), 2),
    (Invoke(AccessorGet("find"), [AccessorGet("a"), Function(["i"], Program([Equals([AccessorGet("i"), 4])]))]), luna_void),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert luna_eval(
    Program([
      AccessorSet("a", [[1], [2], [3]]), 
      Invoke(AccessorGet("find"), [
        AccessorGet("a"), 
        Function(["i"], Program([
          Invoke(AccessorGet("contains"), [AccessorGet("i"), 2])
        ]))
      ])
    ])
  ) == [2]
  assert_builtin_not_mutate(
    "find",
    [AccessorGet("a"), Function(["j"], Program([Equals([AccessorGet("j"), 2])]))]
  )
  
def test_eval_findindexof():
  def create_program(findindexof_expr):
    return Program([AccessorSet("a", [1, 2, 3]), findindexof_expr])
  cases = [
    (Invoke(AccessorGet("findindexof"), [AccessorGet("a"), Function(["i"], Program([Equals([AccessorGet("i"), 2])]))]), 1),
    (Invoke(AccessorGet("findindexof"), [AccessorGet("a"), Function(["i"], Program([Equals([AccessorGet("i"), 4])]))]), luna_void),
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_not_mutate(
    "find",
    [AccessorGet("a"), Function(["i"], Program([Equals([AccessorGet("i"), 2])]))]
  )
  
def test_eval_slice():
  assert_builtin_fn_call("slice", [[], 0, 2], [])
  def create_program(slice_expr):
    return Program([AccessorSet("a", [1, 2, 3]), slice_expr])
  cases = [
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), 1, 1]), []),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), 0, 3]), [1, 2, 3]),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), -10, 10]), [1, 2, 3]),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), 1, 10]), [2, 3]),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), -10, 2]), [1, 2]),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), 1, 2]), [2]),
    (Invoke(AccessorGet("slice"), [AccessorGet("a"), 2, 1]), [])
  ]
  for i, expected in cases:
    assert luna_eval(create_program(i)) == expected
  assert_builtin_not_mutate("slice", [AccessorGet("a"), 1, 2])

def test_eval_builtin_chains():
  assert_builtin_fn_call("sum", [[1,2,3]], 6)
  assert_builtin_fn_call("difference", [[10,3,2]], 5)
  assert_builtin_fn_call("product", [[2,3,4]], 24)
  assert_builtin_fn_call("quotient", [[24,2,3]], 4)
  assert_builtin_fn_call("remainder", [[10,3]], 1)
  assert_builtin_fn_call("lt", [[1,2,3]], True)
  assert_builtin_fn_call("lte", [[1,2,2]], True)
  assert_builtin_fn_call("gt", [[3,2,1]], True)
  assert_builtin_fn_call("gte", [[3,2,2]], True)
  assert_builtin_fn_call("equals", [[5,5,5]], True)
  assert_builtin_fn_call("notequals", [[1,2,3]], True)
  assert_builtin_fn_call("all", [[True, True, True]], True)
  assert_builtin_fn_call("some", [[False, True, False]], True)

def test_eval_builtin_chain_accessor_arg():
  p = Program([
    AccessorSet("a", [1, 2, 3]),
    Invoke(
      AccessorGet("sum"),
      [AccessorGet("a")]
    ),
  ])
  assert luna_eval(p) == 6
  