# test_eval_functions.py

from ..expressions import *
from ..luna_eval import luna_eval
import pytest

fn = Function(
  ["a", "b"],
  Program([Sum([AccessorGet("a"), AccessorGet("b")])])
)

def test_can_set_and_get_function():
  assert luna_eval(AccessorSet("add_two", fn)) == fn
  assert luna_eval(Program([
    AccessorSet("add_two", fn),
    AccessorGet("add_two")
   ])) == fn
    
def test_function_execution():
  p = Program([
    Invoke(fn, [1, 2])
  ])
  assert luna_eval(p) == 3

def test_function_execution_with_var_lookup():
  p = Program([
    AccessorSet("add_two", fn),
    Invoke(AccessorGet("add_two"), [1, 2])
  ])
  assert luna_eval(p) == 3

def test_function_execution_dynamic_args():
  p = Program([
    AccessorSet("add_two", fn),
    Invoke(
      AccessorGet("add_two"),
      [
        Invoke(AccessorGet("add_two"), [1, 2]),
        Invoke(AccessorGet("add_two"), [3, 4])
      ],
    )
  ])
  assert luna_eval(p) == 10

def test_function_call_invalid_args_or_fn():
  with pytest.raises(Exception):
    assert luna_eval(Program([
    AccessorSet("add_two", fn),
    Invoke(AccessorGet("add_two"), [1])
  ]))

def test_scopes():
  p1 = Program([
    AccessorSet("add_two", fn),
    AccessorSet("a", 1),
    AccessorSet("b", 2),
    Invoke(
      AccessorGet("add_two"),
      [AccessorGet("a"), AccessorGet("b")],
    )
  ])
  assert luna_eval(p1) == 3

  set_inner = Function(
    ["val"],
    Program([AccessorSet("a", AccessorGet("val"))])
  )
  p2 = Program([
    AccessorSet("set_inner", set_inner),
    AccessorSet("a", 1),
    Invoke(
      AccessorGet("set_inner"),
      [9],
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p2) == 1

def test_function_return():
  return_two = Function(
    [],
    Program([
      AccessorSet("a", 2),
      Return(AccessorGet("a")),
      AccessorSet("a", 4),
    ])
  )
  p = Program([
    AccessorSet("return_two", return_two),
    Invoke(
      AccessorGet("return_two"),
      [],
    )
  ])
  assert luna_eval(p) == 2

def test_function_nested_return():
  inner_fn = Function(
    [],
    Program([Return(2)])
  )
  outer_fn = Function(
    [],
    Program([
      Invoke(
        AccessorGet("inner_fn"),
        [],
      ),
      Return(3)
    ])
  )
  p = Program([
    AccessorSet("inner_fn", inner_fn),
    AccessorSet("outer_fn", outer_fn),
    AccessorSet("three", 0),
    AccessorSet("three", Invoke(
      AccessorGet("outer_fn"),
      [],
    )),
    AccessorGet("three")
  ])
  assert luna_eval(p) == 3

def test_var_set_global():
  p = Program([
    AccessorSet("a", 1),
    Invoke(Function(
      [],
      Program([AccessorSet("a", 3, True)])
    )),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3
  p1 = Program([
    Invoke(Function(
      [],
      Program([
        AccessorSet("a", 3, True),
        AccessorGet("a")
      ])
    )),
  ])
  assert luna_eval(p1) == 3
