# test_eval.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..LunaMap import LunaMap
from ..equals import luna_equals
from ..LunaVoid import luna_void
import pytest

def make_num_two_node():
  return Sum([1, 1])

def test_eval_empty_program():
  assert luna_eval(Program([])) == False

def test_eval_non_expression():
  with pytest.raises(Exception):
    assert luna_eval({})
    
def test_eval_non_env():
  with pytest.raises(Exception):
    assert luna_eval(3, "nonenv")

def test_eval_env_isolation():
  luna_eval(AccessorSet('my_var', 3))
  with pytest.raises(Exception):
    assert luna_eval(AccessorGet('my_var'))

def test_get_and_set_variables():
  luna_eval(Program([
    AccessorSet("a", 1),
    AccessorGet("a")
  ])) == 1
  luna_eval(Program([
    AccessorSet("a", make_num_two_node()),
    AccessorGet("a")
  ])) == 2
  with pytest.raises(Exception):
    luna_eval(Program([
      AccessorSet("a", 1),
      AccessorGet("b")
    ]))

def test_eval_values():
  assert luna_eval(3) == 3
  assert luna_eval(0) == 0
  assert luna_eval("foo") == "foo"
  assert luna_eval("") == ""
  assert luna_eval(True) == True
  assert luna_eval(False) == False
  assert luna_eval([1,2]) == [1,2]
  assert luna_eval(LunaMap([])).items() == []

def test_eval_lists():
  assert luna_eval(ListExpr([1,2])) == [1,2]
  assert luna_eval(ListExpr([])) == []
  assert luna_eval(ListExpr([1+1,2+2])) == [2,4]
  assert luna_eval(ListExpr([
    Product([2,3]),
    Product([3,3]),
    Product([4,3]),
  ])) == [6,9,12]

def test_eval_maps():
  assert luna_equals(luna_eval(MapExpr([["k", "v"]])), LunaMap([["k", "v"]]))
  assert luna_equals(luna_eval(MapExpr([])), LunaMap([]))
  assert luna_equals(luna_eval(MapExpr([[1+1,2+2]])), LunaMap([[2,4]]))
  assert luna_equals(luna_eval(MapExpr([
    [Product([2,3]),Product([3,4])],
    [Sum([2,3]),Sum([3,4])],
  ])), LunaMap([
    [6,12],
    [5,7]
  ]))
  with pytest.raises(Exception):
    luna_eval(MapExpr([[1,2,3]]))

def test_eval_program_returns_last_expr_only():
  assert luna_eval(Program([
    1,
    2
  ])) == 2

def test_block_return_outside_fn_throws():
  with pytest.raises(Exception):
    assert luna_eval(Program([
      1,
      Return(2),
      3,
    ]))

def test_eval_frozen_block():
  assert luna_eval(Program([
    AccessorSet("a", 1),
    AccessorSet("foo", Frozen(AccessorSet("a", 2))),
    AccessorGet("a")
  ])) == 1
  assert luna_eval(Program([
    AccessorSet("a", 1),
    AccessorSet("foo", Frozen(AccessorSet("a", 2))),
    Invoke(AccessorGet("foo")),
    AccessorGet("a")
  ])) == 2

def test_eval_variables():
  assert luna_eval(Program([
    AccessorSet('my_var', 3),
  ])) == 3
  assert luna_eval(Program([
    AccessorSet('my_var', 3),
    AccessorGet('my_var')
  ])) == 3
  with pytest.raises(Exception):
    luna_eval(AccessorGet("not_set"))
  with pytest.raises(Exception):
    luna_eval(AccessorSet(3, 3))
  with pytest.raises(Exception):
    luna_eval(AccessorGet(3,))
  
def test_eval_inverse():
  assert luna_eval(Inverse(3)) == -3
  assert luna_eval(Inverse(make_num_two_node())) == -2

def test_eval_all():
  assert luna_eval(All([True, False])) == False
  assert luna_eval(All([1, 2])) == True
  assert luna_eval(All([1, 0])) == False
  assert luna_eval(All([0, 0])) == False
  assert luna_eval(All([make_num_two_node(), make_num_two_node()])) == True

def test_eval_some():
  assert luna_eval(Some([True, False])) == True
  assert luna_eval(Some([1, 2])) == True
  assert luna_eval(Some([1, 0])) == True
  assert luna_eval(Some([0, 0])) == False
  assert luna_eval(Some([make_num_two_node(), make_num_two_node()])) == True

def test_eval_equality_chain():
  assert luna_eval(EqualityChain(
    [1,1,1],
    [EqualityOp.EQUALS, EqualityOp.EQUALS]
  )) == True
  assert luna_eval(EqualityChain(
    [1,2,3,3,2,1],
    [EqualityOp.LT, EqualityOp.LTE, EqualityOp.EQUALS, EqualityOp.GT, EqualityOp.GTE]
  )) == True
  assert luna_eval(EqualityChain(
    [1,1,2],
    [EqualityOp.EQUALS, EqualityOp.EQUALS]
  )) == False
  assert luna_eval(EqualityChain(
    [9,2,3,3,2,1],
    [EqualityOp.LT, EqualityOp.LTE, EqualityOp.EQUALS, EqualityOp.GT, EqualityOp.GTE]
  )) == False
  assert luna_eval(EqualityChain(
    [make_num_two_node(), make_num_two_node()],
    [EqualityOp.LTE]
  )) == True
  assert luna_eval(Equals([1, 1, 1])) == True
  assert luna_eval(Equals([1, 2, 1])) == False
  assert luna_eval(NotEquals([1, 1, 1])) == False
  assert luna_eval(NotEquals([1, 2, 3])) == True
  assert luna_eval(NotEquals([1, 2, 1])) == True
  assert luna_eval(NotEquals([1, 2, 2, 1])) == False
  assert luna_eval(NotEquals([1, 1, 2, 2])) == False
  assert luna_eval(NotEquals([1, 1, 2, 2])) == False
  assert luna_eval(EqualityChain(
    [1, 2, 2, 1],
    [EqualityOp.NOTEQUALS, EqualityOp.EQUALS, EqualityOp.NOTEQUALS]
  )) == True

def test_eval_addition_chain():
  # same type
  assert luna_eval(Sum([True, False, True])) == 2
  assert luna_eval(Sum([1,2,3])) == 6
  assert luna_eval(Sum(["a", "b", "c"])) == "abc"
  assert luna_eval(Sum([[1], [2], [3]])) == [1, 2, 3]
  assert luna_eval(Sum([make_num_two_node(), make_num_two_node()])) == 4
  # different type
  assert luna_eval(Sum([False, 1])) == 1
  assert luna_eval(Sum([False, 1, "2"])) == "12"
  assert luna_eval(Sum([False, 1, "2", [4]])) == ["1", "2", 4]
  # same type
  assert luna_eval(Difference([True, False, True, True])) == -1
  assert luna_eval(Difference([1,2,3])) == -4
  assert luna_eval(Difference(["abc", "c", "b"])) == "a"
  assert luna_eval(Difference([[1, 2, 3], [3], [2]])) == [1]
  assert luna_eval(Difference([make_num_two_node(), make_num_two_node()])) == 0
  # different type
  assert luna_eval(Difference([False, 1])) == -1
  assert luna_eval(Difference([False, 1, "2"])) == "-1"
  assert luna_eval(Difference([False, 1, "2", [4]])) == ["-", "1"]
  # interesting examples
  assert luna_eval(Difference([True, 1])) == 0
  assert luna_eval(Difference([12345, "345"])) == "12"
  assert luna_eval(Difference([12345, "345", 2])) == "1"
  assert luna_eval(Difference([12345, [12345]])) == []
  assert luna_eval(Difference([True, 1, 1, 1])) == -2
  assert luna_eval(Difference([True, 1, 1, 1, "ue"])) == "-2"
  assert luna_eval(Difference(["footrue", True, "o", "o"])) == "f"
  # cross type
  assert luna_eval(AdditionChain([1, 2, 3, 4], [AdditionOp.PLUS, AdditionOp.MINUS, AdditionOp.PLUS])) == 4

def test_eval_multiplication_chain():
  assert luna_eval(Product([1, 2, 3])) == 6
  assert luna_eval(Quotient([6, 3, 2])) == 1
  assert luna_eval(RemainderAll([3, 6, 6])) == 3
  assert luna_eval(Product([make_num_two_node(), make_num_two_node()])) == 4
  assert luna_eval(Quotient([make_num_two_node(), make_num_two_node()])) == 1
  assert luna_eval(RemainderAll([make_num_two_node(), make_num_two_node()])) == 0
  assert luna_eval(MultiplicationChain(
    [4, 3, 2, 3],
    [MultiplicationOp.TIMES, MultiplicationOp.DIVIDE, MultiplicationOp.TIMES]
  )) == 18
  assert luna_eval(MultiplicationChain(
    [4, 3, 2, 3, 5],
    [MultiplicationOp.TIMES, MultiplicationOp.DIVIDE, MultiplicationOp.TIMES, MultiplicationOp.PERCENT]
  )) == 3

def test_eval_exponent():
  assert luna_eval(Exponent([2, 3])) == 8
  assert luna_eval(Exponent([make_num_two_node(), make_num_two_node(), make_num_two_node()])) == 16

def test_eval_invoke_random_stuff():
  assert luna_eval(Invoke(All([True, True]))) == True

def test_void_coalescing():
  p = Program([
    VoidCoalescing(luna_void, 2)
  ])
  assert luna_eval(p) == 2
  p = Program([
    VoidCoalescing(1, 2)
  ])
  assert luna_eval(p) == 1
  p = Program([
    VoidCoalescing(False, 2)
  ])
  assert luna_eval(p) == False
