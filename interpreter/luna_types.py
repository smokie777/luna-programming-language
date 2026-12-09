# luna_types.py

from enum import StrEnum
from pydantic.dataclasses import dataclass

@dataclass
class Expression:
  pass

@dataclass
class LvMap:
  pass

@dataclass
class LvUnit:
  pass

@dataclass
class LvVoid:
  pass


# .luna types
class LvTypes(StrEnum):
  TYPE = "type"
  STRING = "string"
  BOOLEAN = "boolean"
  NUMBER = "number"
  LIST = "list"
  MAP = "map"
  UNIT = "unit"
  VOID = "void"
  FUNCTION = "function"
  BUILTINFUNCTION = "builtinfunction"
  UNKNOWN = "unknown"

@dataclass
class LvType:
  types: set[str]
  
# interpreter types
type LvString = str
type LvBool = bool
type LvNum = int | float
type LvPrimitive = LvString | LvBool | LvNum
type Lv = LvPrimitive | list[Lv] | LvMap | LvUnit | LvVoid | LvType
type EvalExpr = Lv | Expression
