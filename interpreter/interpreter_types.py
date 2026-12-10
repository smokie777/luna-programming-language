# interpreter_types.py

from dataclasses import dataclass
from .LunaVoid import LunaVoid
from .LunaMap import LunaMap
from .LunaUnit import LunaUnit
from .LunaBlueprint import LunaBlueprint

@dataclass
class Expression:
  pass

# interpreter types
type LvString = str
type LvBool = bool
type LvNum = int | float
type LvPrimitive = LvString | LvBool | LvNum
type Lv = LvPrimitive | list[Lv] | LunaMap | LunaBlueprint | LunaUnit | LunaVoid
type EvalExpr = Lv | Expression
