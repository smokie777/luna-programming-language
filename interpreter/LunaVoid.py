# luna_void.py

from pydantic.dataclasses import dataclass
from .interpreter_types import LvVoid

@dataclass
class LunaVoid(LvVoid):
  def __init__(self):
    pass
  
  def __repr__(self):
    return f'{type(self).__name__}'

  def __str__(self):
    return 'void'

luna_void = LunaVoid()
