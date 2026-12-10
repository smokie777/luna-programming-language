# test_unit.py

from ..expressions import *
from ..luna_eval import luna_eval
from ..equals import luna_equals
from ..LunaMap import LunaMap
from ..LunaUnit import LunaUnit
from ..LunaBlueprint import LunaBlueprint
from ..LunaVoid import luna_void
from .test_utils import assert_builtin_fn_call, do_builtin_fn_call
import pytest

def make_sample_blueprints():
  vehicle = LunaBlueprint("vehicle", luna_void, LunaMap())
  car = LunaBlueprint("car", vehicle, LunaMap([["color", "white"]]))
  ford = LunaBlueprint("ford", car, LunaMap([["ford_id", "unset"]]))
  return (vehicle, car, ford)

def test_blueprint():
  vehicle, car, ford = make_sample_blueprints()
  assert vehicle.name == "vehicle"
  assert luna_equals(vehicle.parent, luna_void)
  assert luna_equals(vehicle.props, LunaMap())
  assert car.name == "car"
  assert luna_equals(car.parent.name, "vehicle")
  assert luna_equals(car.props, LunaMap([["color", "white"]]))
  assert ford.name == "ford"
  assert luna_equals(ford.parent.name, "car")
  assert luna_equals(ford.parent.props, LunaMap([["color", "white"]]))
  assert luna_equals(ford.parent.parent.name, "vehicle")
  assert luna_equals(ford.props, LunaMap([["ford_id", "unset"]]))

def test_blueprint_print():
  vehicle, car, ford = make_sample_blueprints()
  assert vehicle.__str__() == "<Blueprint>vehicle"
  assert car.__str__() == "<Blueprint>car<inherits>vehicle"
  assert ford.__str__() == "<Blueprint>ford<inherits>car<inherits>vehicle"

def test_blueprint_isinstance():
  vehicle, car, ford = make_sample_blueprints()
  assert vehicle.luna_isinstance(vehicle)
  assert car.luna_isinstance(car)
  assert car.luna_isinstance(vehicle)
  assert ford.luna_isinstance(ford)
  assert ford.luna_isinstance(car)
  assert ford.luna_isinstance(vehicle)
  assert car.luna_isinstance(ford) == False

def test_blueprint_to_map():
  drink = LunaBlueprint("drink", luna_void, LunaMap([
    ["type", "none"], ["is_drink", True], ["cashier", False]
  ]))
  coffee = LunaBlueprint("coffee", drink, LunaMap([
    ["type", "coffee"], ["color", "brown"]
  ]))
  latte = LunaBlueprint("latte", coffee, LunaMap([
    ["price", 3], ["cashier", "jenna"]
  ]))
  assert luna_equals(latte.to_map(), LunaMap([
    ["type", "coffee"], ["is_drink", True], ["cashier", "jenna"], ["color", "brown"], ["price", 3]
  ]))

def test_unit_construction():
  eat = Function([], Program([]))
  bug = LunaBlueprint("bug", luna_void, LunaMap([
    ["type", "insect"], ["species", "unset"]
  ]))
  silverfish = LunaBlueprint("silverfish", bug, LunaMap([
    ["species", "silverfish"], ["eat", luna_void]
  ]))
  silverfish = LunaUnit(LunaMap([
    ["eat", eat]
  ]), silverfish)
  assert luna_equals(silverfish.map.get("type"), "insect")
  assert luna_equals(silverfish.map.get("species"), "silverfish")
  assert isinstance(silverfish.map.get("eat"), Function)
  assert isinstance(silverfish.map.get("eat").binding_scope_state, LunaMap)
  with pytest.raises(Exception):
    LunaUnit(LunaMap([
      ["key_not_in_blueprint", "foo"]
    ]))

def test_invoking_blueprint_creates_unit():
  _, _, ford = make_sample_blueprints()
  result = luna_eval(Invoke(ford, [LunaMap([["color", "red"]])]))
  assert isinstance(result, LunaUnit)
  assert result.map.get("ford_id") == "unset"
  assert result.map.get("color") == "red"
  result_no_additional_props = luna_eval(Invoke(ford, []))
  assert isinstance(result_no_additional_props, LunaUnit)
  assert result_no_additional_props.map.get("ford_id") == "unset"
  assert result_no_additional_props.map.get("color") == "white"

def test_blueprint_builtins():
  b = do_builtin_fn_call('blueprint', ["foo", luna_void, LunaMap([
    ["is_foo", True]
  ])])
  assert luna_equals(b.name, "foo")
  assert luna_equals(b.props, LunaMap([["is_foo", True]]))
  vehicle, car, ford = make_sample_blueprints()
  assert_builtin_fn_call('isinstance', [car, car], True)
  assert_builtin_fn_call('isinstance', [car, vehicle], True)
  assert_builtin_fn_call('isinstance', [vehicle, car], False)
  car_unit = LunaUnit(LunaMap(), car)
  assert_builtin_fn_call('isinstance', [car_unit, car], True)
  assert_builtin_fn_call('isinstance', [car_unit, ford], False)

def test_unit_accessors():
  u = LunaUnit(
    LunaMap([["foo", "baz"]]),
    LunaBlueprint("test_blueprint", luna_void, LunaMap([["foo", "bar"]]))
  )
  p = Program([
    AccessorSet("my_unit", u),
    AccessorGet(["my_unit", "foo"])
  ])
  assert luna_eval(p) == "baz"
  p = Program([
    AccessorSet("my_unit", u),
    AccessorSet(["my_unit", "foo"], "updated"),
    AccessorGet(["my_unit", "foo"])
  ])
  assert luna_eval(p) == "updated"

def test_unit_setter_scope():
  set_foo = Function([], Program([
    AccessorSet("foo", "updated", True)
  ]))
  u = LunaUnit(
    LunaMap([["foo", "baz"], ["set_foo", set_foo]]),
    LunaBlueprint("test_blueprint", luna_void, LunaMap([
      ["foo", "bar"], ["set_foo", luna_void]
    ]))
  )
  p = Program([
    AccessorSet("my_unit", u),
    Invoke(AccessorGet(["my_unit", "set_foo"]), []),
    AccessorGet(["my_unit", "foo"])
  ])
  assert luna_eval(p) == "updated"

def test_unit_cannot_add_or_delete_props():
  u = LunaUnit(
    LunaMap([["foo", "baz"]]),
    LunaBlueprint("test_blueprint", luna_void, LunaMap([["foo", "bar"]]))
  )
  with pytest.raises(Exception):
    u.map.delete("foo")
  with pytest.raises(Exception):
    u.map.set("foo1", "baz1")
  u.map.set("foo", "foo1")
  