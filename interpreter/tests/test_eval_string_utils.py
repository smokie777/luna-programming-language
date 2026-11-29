# test_eval_string_utils.py

from ..expressions import *
from .test_utils import assert_builtin_fn_call
import pytest

def test_eval_trim():
  assert_builtin_fn_call("trim", ["    trim_me!   "], "trim_me!")

def test_eval_trimleft():
  assert_builtin_fn_call("trimleft", [" trim_me! "], "trim_me! ")

def test_eval_trimright():
  assert_builtin_fn_call("trimright", [" trim_me! "], " trim_me!")

def test_eval_uppercase():
  assert_builtin_fn_call("uppercase", ["aBc"], "ABC")

def test_eval_lowercase():
  assert_builtin_fn_call("lowercase", ["aBc"], "abc")

def test_eval_get():
  assert_builtin_fn_call("get", ["abc", 1], "b")
  assert_builtin_fn_call("get", ["abc", -9], "a")
  assert_builtin_fn_call("get", ["abc", 100], "c")
  assert_builtin_fn_call("get", ["", 2], False)

def test_eval_getindexof():
  assert_builtin_fn_call("getindexof", ["abc", "a"], 0)
  assert_builtin_fn_call("getindexof", ["abc", "d"], False)
  with pytest.raises(Exception):  
    assert_builtin_fn_call("getindexof", ["abc1", 1], False)

def test_eval_contains():
  assert_builtin_fn_call("contains", ["abc", "a"], True)
  assert_builtin_fn_call("contains", ["abc", "d"], False)
  with pytest.raises(Exception):
    assert_builtin_fn_call("contains", ["abc1", 1], False)

def test_eval_slice():
  assert_builtin_fn_call("slice", ["abc", -5, 1], "a")
  assert_builtin_fn_call("slice", ["abc", 1, 2], "b")
  assert_builtin_fn_call("slice", ["abc", 2, 5], "c")
  assert_builtin_fn_call("slice", ["abc", 5, 2], "")
  assert_builtin_fn_call("slice", ["", 0, 2], "")
