# interpreter_types.py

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
  
# interpreter types
type LvString = str
type LvBool = bool
type LvNum = int | float
type LvPrimitive = LvString | LvBool | LvNum
type Lv = LvPrimitive | list[Lv] | LvMap | LvUnit | LvVoid
type EvalExpr = Lv | Expression
