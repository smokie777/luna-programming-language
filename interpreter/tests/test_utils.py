# test_utils.py
from ..expressions import Invoke, AccessorGet
from ..luna_eval import luna_eval
from ..equals import luna_equals

def do_builtin_fn_call(name: str, args: list):
  return luna_eval(Invoke(AccessorGet(name), args))

def assert_builtin_fn_call(name: str, args: list, expected):
  assert luna_equals(do_builtin_fn_call(name, args), expected)
