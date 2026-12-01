# Map.py

from pydantic.dataclasses import dataclass
from pydantic import Field
from .luna_types import EvalExpr, LvMap
from .utils import luna_throw
from .equals import luna_equals

# Note: pydantic dataclasses automatically handles type checking.

@dataclass
class Map(LvMap):
  aa: list[list[EvalExpr]] = Field(default_factory=list)
  
  def __post_init__(self):
    if any([len(l) != 2 for l in self.aa]):
      luna_throw(f'Every entry in a Map must be a key-value pair. Got: {self.aa}')
    for i in range(len(self.aa)):
      for j in range(i + 1, len(self.aa)):
        if luna_equals(self.aa[i][0], self.aa[j][0]):
          luna_throw(f'Every key in a Map must be unique. Got duplicate key: {self.aa[i][0]}')

  def size(self):
    return len(self.aa)

  def items(self):
    return self.aa
  
  def containskey(self, target_key):
    for k, _ in self.aa:
      if luna_equals(k, target_key):
        return True
    return False

  def containskvp(self, target_key, target_value):
    for k, v in self.aa:
      if luna_equals(k, target_key) and luna_equals(v, target_value):
        return True
    return False

  def get(self, target_key):
    for k, v in self.aa:
      if luna_equals(k, target_key):
        return v
    luna_throw(f'Could not access non-existent Map key: {target_key}')

  def set(self, k, v):
    for idx, kvp in enumerate(self.aa):
      if luna_equals(kvp[0], k):
        self.aa[idx][1] = v
        return v
    self.aa.append([k, v])
    return v

  def delete(self, target_key):
    for idx, kvp in enumerate(self.aa):
      if luna_equals(kvp[0], target_key):
        self.aa.pop(idx)
    return self.aa
  