# test_unit.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..equals import luna_equals
from ..LunaMap import LunaMap
from ..LunaUnit import LunaUnit
import pytest

def assert_unit(exprs, expected):
  unit_map = LunaMap([
    ["foo", 1],
    ["add_foo", Function(
      ["val"],
      Program([AccessorSet(["foo"], Sum([AccessorGet(["foo"]), AccessorGet("val")]), True)]),
      None
    )]
  ])
  unit_map.get("add_foo").binding_scope_state = unit_map
  result = luna_eval(Program(
    [AccessorSet(["my_unit"], LunaUnit(unit_map))]
    + exprs
  ))
  assert luna_equals(result, expected)

def test_get_unit_property_value():
  assert_unit([AccessorGet(["my_unit", "foo"])], 1)

def test_unit_fn_can_modify_property():
  assert_unit([
    Invoke(AccessorGet(["my_unit", "add_foo"]), [2]),
    AccessorGet(["my_unit", "foo"])
  ], 3)

def test_unit_can_add_new_property():
  assert_unit([
    AccessorSet(["my_unit", "bar"], "barz"),
    AccessorGet(["my_unit", "bar"])
  ], "barz")
