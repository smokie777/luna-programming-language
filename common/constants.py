# constants.py

from enum import StrEnum

# these keywords describe language syntax, and cannot be used as variable names
class ReservedKeywords(StrEnum):
  FALSE = "false"
  TRUE = "true"
  VOID = "void"
  CONTINUE = "continue"
  RETURN = "return"
  BREAK = "break"
  FUNCTION = "function"
  F = "f"
  LOOP = "loop"
  SWITCH = "switch"
  IF = "if"
  ELSE = "else"
  MAP = "map"

# these keywords describe built-in function names, and can be used as variable names,
# but a warning will be printed in the console if they are.
from enum import StrEnum


class BuiltinKeywords(StrEnum):
  # GENERIC
  PRINT = "print"
  TEST = "test"
  BOOLEAN = "boolean"
  STRING = "string"
  NUMBER = "number"
  LIST = "list"
  ISBOOLEAN = "isboolean"
  ISSTRING = "isstring"
  ISNUMBER = "isnumber"
  ISLIST = "islist"
  SIZE = "size"
  GETINDEXOF = "getindexof"
  CONTAINS = "contains"
  SLICE = "slice"
  REPLACE = "replace"
  ERROR = "error"
  HTTPGET = "httpget"
  HTTPPOST = "httppost"

  # LIST
  LMAP = "lmap"
  FILTER = "filter"
  INSERT = "insert"
  POP = "pop"
  FIND = "find"
  FINDINDEXOF = "findindexof"
  SUM = "sum"
  DIFFERENCE = "difference"
  PRODUCT = "product"
  QUOTIENT = "quotient"
  REMAINDER = "remainder"
  LT = "lt"
  LTE = "lte"
  GT = "gt"
  GTE = "gte"
  EQUALS = "equals"
  NOTEQUALS = "notequals"
  ALL = "all"
  SOME = "some"

  # MAP
  CONTAINSKEY = "containskey"
  CONTAINSVALUE = "containsvalue"
  KEYS = "keys"
  VALUES = "values"
  PAIRS = "pairs"
  DELETE = "delete"

  # STRING
  TRIM = "trim"
  TRIMLEFT = "trimleft"
  TRIMRIGHT = "trimright"
  UPPERCASE = "uppercase"
  LOWERCASE = "lowercase"

  # NUMBER
  MAX = "max"
  MIN = "min"
  ROUND = "round"
  
RESERVED_KEYWORDS_SET = { e.value for e in ReservedKeywords }
BUILTIN_KEYWORDS_SET = { e.value for e in BuiltinKeywords }
