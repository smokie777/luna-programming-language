# Trace.py

from dataclasses import dataclass

@dataclass(frozen=True)
class Trace:
  filename: str
  line_number: int
  col_number: int
  