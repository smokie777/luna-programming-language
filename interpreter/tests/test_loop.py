# test_loop.py

from ..expressions import *
from ..luna_eval import luna_eval
import pytest

def test_loop_number_iterable():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      3,
      None,
      None,
      Program([AccessorSet("a", Sum([AccessorGet("a"), 2]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 6
  p = Program([
    AccessorSet("a", 0),
    Loop(
      3,
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("index")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3
  p = Program([
    AccessorSet("a", 0),
    Loop(
      3,
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("item")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3

def test_loop_string_iterable():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      "abc",
      None,
      None,
      Program([AccessorSet("a", Sum([AccessorGet("a"), 2]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 6
  p = Program([
    AccessorSet("a", 0),
    Loop(
      "abc",
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("index")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3
  p = Program([
    AccessorSet("a", ""),
    Loop(
      "abc",
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("item")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == "abc"

def test_loop_list_iterable():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([AccessorSet("a", Sum([AccessorGet("a"), 2]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 6
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("index")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3
  p = Program([
    AccessorSet("a", ""),
    Loop(
      ["a", "b", "c"],
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("item")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == "abc"

def test_list_iterable():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([AccessorSet("a", Sum([AccessorGet("a"), 2]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 6
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("index")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 3
  p = Program([
    AccessorSet("a", ""),
    Loop(
      ["a", "b", "c"],
      "item",
      "index",
      Program([AccessorSet("a", Sum([AccessorGet("a"), AccessorGet("item")]), True)]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == "abc"

def test_cant_continue_break_outside_loop():
  p1 = Program([
    AccessorSet("a", 0),
    Break(),
    AccessorGet("a")
  ])
  p2 = Program([
    AccessorSet("a", 0),
    Continue(),
    AccessorGet("a")
  ])
  with pytest.raises(Exception):
    assert luna_eval(p1) == 0
  with pytest.raises(Exception):
    assert luna_eval(p2) == 0
  with pytest.raises(Exception):
    assert luna_eval(Break()) == 0
  with pytest.raises(Exception):
    assert luna_eval(Continue()) == 0

def test_loop_break():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([
        AccessorSet("a", Sum([AccessorGet("a"), 2]), True),
        Break(),
        AccessorSet("a", Sum([AccessorGet("a"), 100]), True)
      ]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 2

def test_loop_continue():
  p = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([
        AccessorSet("a", Sum([AccessorGet("a"), 2]), True),
        Continue(),
        AccessorSet("a", Sum([AccessorGet("a"), 100]), True)
      ]),
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 6

def test_loop_return_can_return_outer_function():
  fn = Function(
    [],
    Program([
      Loop(
        ["a", "b", "c"],
        None,
        None,
        Program([
          AccessorSet("a", Sum([AccessorGet("a"), 1]), True),
          Return(AccessorGet("a")),
          AccessorSet("a", Sum([AccessorGet("a"), 100]), True)
        ]),
      )
    ])
  )
  p = Program([
    AccessorSet("fn", fn),
    AccessorSet("a", 0),
    AccessorSet("a", Invoke(AccessorGet("fn"), [])),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 1

def test_cant_break_continue_inside_fn_outside_loop():
  break_fn = Function(
    [],
    Program([Break()])
  )
  continue_fn = Function(
    [],
    Program([Break()])
  )
  p_break = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([
        AccessorSet("a", Sum([AccessorGet("a"), 1]), True),
        Invoke(break_fn, []),
        AccessorSet("a", Sum([AccessorGet("a"), 1]), True)
      ]),
    ),
    AccessorGet("a")
  ])
  p_continue = Program([
    AccessorSet("a", 0),
    Loop(
      ["a", "b", "c"],
      None,
      None,
      Program([
        AccessorSet("a", Sum([AccessorGet("a"), 1]), True),
        Invoke(continue_fn, []),
        AccessorSet("a", Sum([AccessorGet("a"), 1]), True)
      ]),
    ),
    AccessorGet("a")
  ])
  with pytest.raises(Exception):
    assert luna_eval(p_continue)
  with pytest.raises(Exception):
    assert luna_eval(p_break)
