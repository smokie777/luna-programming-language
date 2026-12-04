# operators.py

from enum import StrEnum

class EqualityOp(StrEnum):
  LT = "<"
  GT = ">"
  LTE = "<="
  GTE = ">="
  EQUALS = "="
  NOTEQUALS = "!="

class AdditionOp(StrEnum):
  PLUS = "+"
  MINUS = "-"

class MultiplicationOp(StrEnum):
  TIMES = "*"
  DIVIDE = "/"
  PERCENT = "%"
  