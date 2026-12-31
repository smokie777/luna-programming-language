# Trace.py

from dataclasses import dataclass
from typing import Any
from .luna_print import red

# immutable class used in stack traces
@dataclass(frozen=True)
class Trace:
  filename: str
  line_number: int
  col_number: int
  invokable_name: Any = "" # TODO: convert to EvalExpr once all expressions have __str__
  def __str__(self):
    return f'in {red(f'"{self.filename}.luna"')}, line {red(self.line_number)}, col {red(self.col_number)}, {red(f'{self.invokable_name}():')}'

placeholder_trace = Trace("placeholder_trace", 0, 0, "")
