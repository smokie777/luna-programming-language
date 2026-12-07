# luna_types.py

from pydantic.dataclasses import dataclass
from .luna_void import LunaVoid

@dataclass
class Expression:
  pass

@dataclass
class LvMap:
  pass

@dataclass
class LvUnit:
  pass

type LvNum = int | float
type LvPrimitive = str | bool | LvNum
type Lv = LvPrimitive | list[Lv] | LvMap | LunaVoid | LvUnit
type EvalExpr = Lv | Expression | list[EvalExpr]
