# test_eval_string_utils.py

from .test_utils import assert_builtin_fn_call
from ..LunaVoid import luna_void

def test_eval_max():
  assert_builtin_fn_call("max", [[]], luna_void)
  assert_builtin_fn_call("max", [[3,1,4,2]], 4)

def test_eval_min():
  assert_builtin_fn_call("min", [[]], luna_void)
  assert_builtin_fn_call("min", [[3,1,4,2]], 1)

def test_eval_round():
  assert_builtin_fn_call("round", [3, -1], 3)
  assert_builtin_fn_call("round", [3, 0], 3)
  assert_builtin_fn_call("round", [3, 1], 3)
  assert_builtin_fn_call("round", [3.3, -1], 3)
  assert_builtin_fn_call("round", [3.3, 0], 3)
  assert_builtin_fn_call("round", [3.3], 3)
  assert_builtin_fn_call("round", [3.3, 1], 3.3)
  assert_builtin_fn_call("round", [3.3, 2], 3.3)
  