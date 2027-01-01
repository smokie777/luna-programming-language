# test_eval_builtins_filesystem.py

from ..expressions import *
from .test_utils import assert_builtin_fn_call
from ..LunaVoid import luna_void

def test_builtin_readfile():
  assert_builtin_fn_call("readfile", ["tests/test.json"], '{\n  "foo": [1, 2]\n}')

def test_builtin_writefile():
  assert_builtin_fn_call("writefile", ["tests/test_write_file.json", '{\n  "foo": "foo"\n}'], luna_void)
  assert_builtin_fn_call("readfile", ["tests/test_write_file.json"], '{\n  "foo": "foo"\n}')
  assert_builtin_fn_call("writefile", ["tests/test_write_file.json", '{\n  "foo": "bar"\n}'], luna_void)
  assert_builtin_fn_call("readfile", ["tests/test_write_file.json"], '{\n  "foo": "bar"\n}')
