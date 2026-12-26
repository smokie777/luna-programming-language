# expressions.py

from dataclasses import dataclass, field
from .interpreter_types import Expression, EvalExpr, LunaMap
from .operators import EqualityOp, AdditionOp, MultiplicationOp
from collections.abc import Callable
from common.error_handling import LunaInterpreterError

@dataclass
class MapExpr(Expression):
  aa: list[list[EvalExpr]]
  def __post_init__(self):
    for l in self.aa:
      if len(l) != 2:
        raise LunaInterpreterError("All inner lists for MapExpr must have length=2")

@dataclass
class ListExpr(Expression):
  l: list[EvalExpr]

@dataclass
class Program(Expression):
  l: list[EvalExpr]

@dataclass
class Frozen(Expression):
  e: EvalExpr
  def __post_init__(self):
    if isinstance(self.e, Frozen):
      raise LunaInterpreterError(f'Cannot Freeze an Expression that is already Frozen: {self.e}')

@dataclass
class Invoke(Expression):
  e: EvalExpr
  args: list[EvalExpr] = field(default_factory=list)

@dataclass
class AccessorGet(Expression):
  path: list[EvalExpr] | str
  def __post_init__(self):
    if not len(self.path):
      raise LunaInterpreterError(f'Accessor path must contain minimum 1 step. Got: 0')

@dataclass
class AccessorSet(Expression):
  path: list[EvalExpr] | str
  e: EvalExpr
  is_global: bool = False
  def __post_init__(self):
    if not len(self.path):
      raise LunaInterpreterError(f'Accessor path must contain minimum 1 step. Got: 0')

@dataclass
class Import(Expression):
  file_rel_path: str
  accessor_paths: list[str]

@dataclass
class Function(Expression):
  params: list[str]
  body: Program
  # binding_scope_state to be populated during evaluation
  binding_scope_state: LunaMap | None = None
  def __str__(self):
    return f'<Function>{self.params}'

@dataclass
class BuiltinFunction(Expression):
  python_fn: Callable
  def __str__(self):
    return '<BuiltinFunction>'

@dataclass
class Switch(Expression):
  condition: EvalExpr
  cases: list[EvalExpr]
  branches: list[EvalExpr]
  default_branch: EvalExpr | None = None
  def __post_init__(self):
    if len(self.cases) != len(self.branches):
      raise LunaInterpreterError(f'Switch number of cases and branches must be equal. Got: {len(self.cases)} cases, {len(self.branches)} branches')

@dataclass
class SwitchCatchAllCase(Expression):
  pass

@dataclass
class IfThenElse(Expression):
  condition: EvalExpr
  if_branch: EvalExpr | None
  else_branch: EvalExpr | None

@dataclass
class Loop(Expression):
  iterable: EvalExpr
  iterator_varname: str | None
  index_varname: str | None
  body: Program

@dataclass
class Return(Expression):
  e: EvalExpr

@dataclass
class Break(Expression):
  pass

@dataclass
class Continue(Expression):
  pass

@dataclass
class Inverse(Expression):
  e: EvalExpr

@dataclass
class All(Expression):
  items: list[EvalExpr]

@dataclass
class Some(Expression):
  items: list[EvalExpr]

def validate_chain(
  items: list[EvalExpr],
  operators: list[EqualityOp] | list[AdditionOp] | list[MultiplicationOp],
  chain_description = str
):
  if len(items) < 2 or len(operators) + 1 != len(items):
    raise LunaInterpreterError(f"{chain_description} must have n items and n - 1 operators, where n >= 2. Got: {len(items)} items, {len(operators)} operators.")

@dataclass
class EqualityChain(Expression):
  items: list[EvalExpr]
  operators: list[EqualityOp]
  def __post_init__(self):
    validate_chain(self.items, self.operators, "EqualityChain")

@dataclass
class AdditionChain(Expression):
  items: list[EvalExpr]
  operators: list[AdditionOp]
  def __post_init__(self):
    validate_chain(self.items, self.operators, "AdditionChain")

@dataclass
class MultiplicationChain(Expression):
  items: list[EvalExpr]
  operators: list[MultiplicationOp]
  def __post_init__(self):
    validate_chain(self.items, self.operators, "MultiplicationChain")

@dataclass
class Exponent(Expression):
  items: list[EvalExpr]

# custom Exceptions related to Expression evaluation

@dataclass
class ReturnSignal(Exception):
  e: EvalExpr

@dataclass
class ContinueSignal(Exception):
  pass

@dataclass
class BreakSignal(Exception):
  pass

# helpers to generate chain AST nodes,
# in cases where only 1 operator type is used
def Sum(l: list[EvalExpr]):
  return AdditionChain(l, [AdditionOp.PLUS] * (len(l) - 1))
def Difference(l: list[EvalExpr]):
  return AdditionChain(l, [AdditionOp.MINUS] * (len(l) - 1))
def Product(l: list[EvalExpr]):
  return MultiplicationChain(l, [MultiplicationOp.TIMES] * (len(l) - 1))
def Quotient(l: list[EvalExpr]):
  return MultiplicationChain(l, [MultiplicationOp.DIVIDE] * (len(l) - 1))
def RemainderAll(l: list[EvalExpr]):
  return MultiplicationChain(l, [MultiplicationOp.PERCENT] * (len(l) - 1))
def Lt(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.LT] * (len(l) - 1))
def Lte(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.LTE] * (len(l) - 1))
def Gt(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.GT] * (len(l) - 1))
def Gte(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.GTE] * (len(l) - 1))
def Equals(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.EQUALS] * (len(l) - 1))
def NotEquals(l: list[EvalExpr]):
  return EqualityChain(l, [EqualityOp.NOTEQUALS] * (len(l) - 1))
