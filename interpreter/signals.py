# signals.py

from dataclasses import dataclass
from .interpreter_types import EvalExpr

@dataclass
class ReturnSignal(Exception):
  e: EvalExpr

@dataclass
class ContinueSignal(Exception):
  pass

@dataclass
class BreakSignal(Exception):
  pass
