# test_unit.py

from ..expressions import *
from ..equals import luna_equals
from ..luna_eval import luna_eval
from ..luna_types import LvType, LvTypes
from .test_utils import assert_builtin_fn_call
import pytest

def make_type(s):
  return LvType(set([s]))

def test_type_equality():
  assert luna_equals(make_type(LvTypes.STRING), make_type(LvTypes.STRING))
  assert luna_equals(luna_eval(make_type(LvTypes.STRING)), make_type(LvTypes.STRING))
  assert_builtin_fn_call("type", ["a string"], make_type(LvTypes.STRING))
  assert_builtin_fn_call("type", [{}], make_type(LvTypes.UNKNOWN))
  assert luna_equals(make_type(LvTypes.BOOLEAN), make_type(LvTypes.NUMBER)) == False
  