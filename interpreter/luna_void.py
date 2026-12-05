# luna_void.py

from pydantic.dataclasses import dataclass

@dataclass
class LunaVoid():
  def __init__(self):
    pass
  
  def __repr__(self):
    return f'{type(self).__name__}'

  def __str__(self):
    return 'void'

luna_void = LunaVoid()
