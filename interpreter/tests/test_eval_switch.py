# test_eval_switch.py

from ..expressions import *
from ..luna_eval import luna_eval

def test_if_then_else():
  t = "true result"
  f = "false result"
  assert luna_eval(IfThenElse(True, t, f)) == t
  assert luna_eval(IfThenElse("truthy", t, f)) == t
  assert luna_eval(IfThenElse(False, t, f)) == f
  assert luna_eval(IfThenElse(0, t, f)) == f
  assert luna_eval(IfThenElse(True, None, f)) == False
  assert luna_eval(IfThenElse(False, None, f)) == f
  assert luna_eval(IfThenElse(True, t, None)) == t
  assert luna_eval(IfThenElse(False, f, None)) == False

def test_switch_basic():
  sc = Switch(
    2,
    [(1, "one"), (2, "two"), (3, "three")]
  )
  assert luna_eval(sc) == "two"

def test_switch_default():
  sc = Switch(
    4,
    [(1, "one"), (SwitchCatchAllCase(), "two"), (3, "three")]
  )
  assert luna_eval(sc) == "two"

def test_switch_multi_case_match_first_wins():
  sc = Switch(
    4,
    [(3, "one"), (4, "two"), (4, "three")]
  )
  assert luna_eval(sc) == "two"

def test_switch_non_visited_cases_no_eval():
  p = Program([
    AccessorSet("a", 0),
    Switch(
      4,
      [
        (3, "three"),
        (4, "four"),
        (AccessorSet("a", Sum([AccessorGet("a"), 100])), "AccessorSet")
      ]
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 0

def test_switch_non_visited_branches_no_eval():
  p = Program([
    AccessorSet("a", 0),
    Switch(
      4,
      [
        (3, AccessorSet("a", Sum([AccessorGet("a"), 1]))),
        (4, AccessorSet("a", Sum([AccessorGet("a"), 10]))),
        (5, AccessorSet("a", Sum([AccessorGet("a"), 100])))
      ]
    ),
    AccessorGet("a")
  ])
  assert luna_eval(p) == 10

def test_switch_nesting():
  sc = Switch(
    Switch(
      2,
      [
        (1, "one"),
        (2, "two"),
        (3, "three"),
      ]
    ),
    [("one", "fail"), ("two", "success"), ("three", "fail")]
  )
  assert luna_eval(sc) == "success"

def test_switch_composition():
  assert luna_eval(Program([
    AccessorSet("my_switch", Frozen(Switch(
      2,
      [(1, "one"), (2, "two"), (3, "three")]
    ))),
    AccessorSet("two_variable", AccessorGet("my_switch")),
    Invoke(AccessorGet("two_variable"))
  ])) == "two"

def test_switch_variable_lookup_context():
  assert luna_eval(Program([
    AccessorSet("a", 1),
    AccessorSet("my_switch", Frozen(Switch(
      AccessorGet("a"),
      [(1, "one"), (2, "two"), (3, "three"), (99, "ninetynine")]
    ))),
    AccessorSet("a", 99),
    AccessorSet("result", AccessorGet("my_switch")),
    Invoke(AccessorGet("result"))
  ])) == "ninetynine"
