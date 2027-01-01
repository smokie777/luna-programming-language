# test_eval_builtins_error_handling.py

from ..expressions import *
from .test_utils import assert_builtin_fn_call, do_builtin_fn_call
from ..LunaVoid import luna_void
from ..luna_eval import luna_eval
from runner import run_luna_code
from pathlib import Path
import pytest

def test_builtin_test():
  assert_builtin_fn_call("test", [1, 1], luna_void)
  with pytest.raises(Exception):
    do_builtin_fn_call("test", [1, 2])

def test_builtin_testthrows():
  assert_builtin_fn_call("testthrows", [Quotient([1, 0])], luna_void)
  with pytest.raises(Exception):
    do_builtin_fn_call("testthrows", [1, 1])

def test_throw():
  with pytest.raises(Exception):
    do_builtin_fn_call("throw", ["f"])

def test_builtin_trycatch():
  e = "error occurred"
  throws_custom_error = Invoke(AccessorGet("throw"), ["f"])
  assert_builtin_fn_call("trycatch", [throws_custom_error, e], e)
  assert_builtin_fn_call("trycatch", [throws_custom_error], luna_void) 
  throws_interpreter_error = Quotient([1, 0])
  assert_builtin_fn_call("trycatch", [throws_interpreter_error, e], e)
  throws_test_error = Invoke(AccessorGet("test"), [1, 2])
  assert_builtin_fn_call("trycatch", [throws_test_error, e], e)
  throws_filesystem_error = Import("f", ["f"])
  assert_builtin_fn_call("trycatch", [throws_filesystem_error, e], e)
  doesnt_error = Program([3])
  assert_builtin_fn_call("trycatch", [doesnt_error, e], 3)
  assert_builtin_fn_call("trycatch", [doesnt_error], 3)
  assert_builtin_fn_call("trycatch", [], luna_void)

def test_builtin_trycatch_evaluates_only_what_is_needed():
  p = Program([
    AccessorSet("n", 1),
    Invoke(AccessorGet("trycatch"), [
      AccessorSet("n", Sum([AccessorGet("n"), 1]), True),
      AccessorSet("n", Sum([AccessorGet("n"), 10]), True)
    ]),
    AccessorGet("n")
  ])
  assert luna_eval(p) == 2
  p = Program([
    AccessorSet("n", 1),
    Invoke(AccessorGet("trycatch"), [
      Program([
        AccessorSet("n", Sum([AccessorGet("n"), 1]), True),
        Quotient([1, 0]),
        AccessorSet("n", Sum([AccessorGet("n"), 100]), True),                    
      ]),
      AccessorSet("n", Sum([AccessorGet("n"), 10]), True)
    ]),
    AccessorGet("n")
  ])
  assert luna_eval(p) == 12

def test_builtin_trycatch_can_throw_error_in_catch():
  p = Program([
    Invoke(AccessorGet("trycatch"), [
      Quotient([1, 0]),
      Quotient([1, 0])
    ]),
  ])
  with pytest.raises(Exception):
    luna_eval(p)
  
def test_builtin_trycatch_nested():
  p = Program([
    Invoke(AccessorGet("trycatch"), [
      Quotient([1, 0]),
      Program([
        Invoke(AccessorGet("trycatch"), [
          Quotient([1, 0]),
          1
        ]),
        "return me"
      ])
    ]),
  ])
  assert luna_eval(p) == "return me"
  p = Program([
    Invoke(AccessorGet("trycatch"), [
      Invoke(AccessorGet("trycatch"), [
        Quotient([1, 0]),
        Quotient([1, 0])
      ]),
      "return me"
    ]),
  ])
  assert luna_eval(p) == "return me"

def test_builtin_trycatch_doesnt_brick_other_control_flow():
  p = Program([
    AccessorSet("n", 1),
    Invoke(AccessorGet("trycatch"), [
      Quotient([1, 0]),
      Invoke(Function([], Program([
        AccessorSet("n", 2, True),
        Return(True),
        AccessorSet("n", 3, True),
      ])))
    ]),
    AccessorGet("n")
  ])
  assert luna_eval(p) == 2

def test_error_coalescing():
  p = Program([
    ErrorCoalescing(Quotient([1, 0]), 2)
  ])
  assert luna_eval(p) == 2
  p = Program([
    ErrorCoalescing(Quotient([1, 1]), 2)
  ])
  assert luna_eval(p) == 1

def test_stack_trace(capsys):
  run_luna_code(Path("interpreter/tests/stacktrace_test_file.luna").resolve())
  out = capsys.readouterr().out
  for i in ['test error', 'stacktrace_test_file.luna', 'outer', 'inner', 'throw', '21', '7', '16', '9', '12', '11']:
    assert i in out
  assert "good" not in out
