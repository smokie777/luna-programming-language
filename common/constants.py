# constants.py

from enum import StrEnum
from interpreter.builtins.index import builtins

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
  UNIT = "unit"
  FROM = "from"
  IMPORT = "import"
RESERVED_KEYWORDS_SET = frozenset(e.value for e in ReservedKeywords)

# these keywords describe built-in function names, and can be used as variable names,
# but a warning will be printed in the console if they are.
BUILTIN_KEYWORDS_SET = frozenset(name for name, _ in builtins)
