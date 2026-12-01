# test_recursion.py

from ..expressions import *
from ..luna_eval import luna_eval
import pytest

def test_recursion_factorial_switch():
  fact = Function(
    ["n"],
    Program([
      Switch(
        Lte([AccessorGet("n"), 2]),
        [True, False],
        [
          Return(AccessorGet("n")),
          Return(Product([
            AccessorGet("n"),
            Invoke(AccessorGet("fact"), [Difference([AccessorGet("n"), 1])])
          ]))
        ],
      )
    ])
  )
  p = Program([
    AccessorSet("fact", fact),
    Invoke(AccessorGet("fact"), [4])
  ])
  assert luna_eval(p) == 24

def test_recursion_factorial_if():
  fact = Function(
    ["n"],
    Program([
      IfThenElse(
        Lte([AccessorGet("n"), 2]),
        AccessorGet("n"),
        Product([
          AccessorGet("n"),
          Invoke(AccessorGet("fact"), [Difference([AccessorGet("n"), 1])])
        ])
      )
    ])
  )
  p = Program([
    AccessorSet("fact", fact),
    Invoke(AccessorGet("fact"), [4])
  ])
  assert luna_eval(p) == 24
