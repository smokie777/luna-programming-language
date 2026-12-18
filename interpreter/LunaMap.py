# LunaMap.py

from common.error_handling import LunaInterpreterError
from reprlib import recursive_repr
from textwrap import indent

# Map is a data structure that stores key-value pairs.
# - string, int, and float keys will be stored in a dict.
# - boolean and unhashable keys will be stored in an associative array.
#   - this avoids a python quirk where true and 1 hash to the same thing
class LunaMap():
  def __init__(
    self,
    initial_items_aa: list[list] | None = None
  ):
    from .equals import luna_equals
    if initial_items_aa is None:
      initial_items_aa = []
    self.aa: list[list] = []
    self.d: dict = {}
    self.equals_fn = luna_equals
    self._can_add_or_delete_keys = True
    for k, v in initial_items_aa:
      self.set(k, v)

  @recursive_repr()
  def __repr__(self):
    return f'{type(self).__name__}({self.items()!r})'

  @recursive_repr()
  def __str__(self):
    def format_item(item):
      return str(item) if isinstance(item, LunaMap) else repr(item)
    entries = ',\n'.join(
      f'{format_item(key)}: {format_item(value)}' for key, value in self.items()
    )
    if not entries:
      return '<Map>``'
    return f'<Map>`\n{indent(entries, '  ')}\n`'

  def _is_hashable(self, key):
    return type(key) in (str, int, float)

  def size(self):
    return len(self.aa) + len(self.d)

  def items(self):
    ret = [kvp for kvp in self.aa]
    for k, v in self.d.items():
      ret.append([k, v])
    return ret

  def shallow_copy(self):
    ret = LunaMap()
    for k, v in self.items():
      ret.set(k, v)
    return ret
  
  def containskey(self, target_key):
    if self._is_hashable(target_key):
      return target_key in self.d
    for k, _ in self.aa:
      if self.equals_fn(k, target_key):
        return True
    return False

  def containsvalue(self, target_value):
    for v in self.d.values():
      if self.equals_fn(v, target_value):
        return True
    for _, v in self.aa:
      if self.equals_fn(v, target_value):
        return True
    return False 

  def containskvp(self, target_key, target_value):
    if self._is_hashable(target_key):
      return target_key in self.d and self.equals_fn(self.d[target_key], target_value)
    for k, v in self.aa:
      if self.equals_fn(k, target_key) and self.equals_fn(v, target_value):
        return True
    return False

  def get(self, target_key):
    if self._is_hashable(target_key):
      if target_key in self.d:
        return self.d[target_key]
    else:
      for k, v in self.aa:
        if self.equals_fn(k, target_key):
          return v
    raise LunaInterpreterError(f'Could not access non-existent Map key: {target_key}')

  def set(self, k, v):
    if not self._can_add_or_delete_keys and not self.containskey(k):
      raise LunaInterpreterError(f'This specific Map does not allow adding new keys. Key: {k}')
    if self._is_hashable(k):
      self.d[k] = v
      return v
    for idx, kvp in enumerate(self.aa):
      if self.equals_fn(kvp[0], k):
        self.aa[idx][1] = v
        return v
    self.aa.append([k, v])
    return v

  def delete(self, target_key):
    if not self._can_add_or_delete_keys:
      raise LunaInterpreterError(f'This specific Map does not allow deleting keys. Key: {target_key}')
    if self._is_hashable(target_key):
      if target_key in self.d:
        del self.d[target_key]
        return True
    for idx, kvp in enumerate(self.aa):
      if self.equals_fn(kvp[0], target_key):
        self.aa.pop(idx)
        return True
    return False

  def keys(self):
    return [i[0] for i in self.aa] + list(self.d.keys())

  def values(self):
    return [i[1] for i in self.aa] + list(self.d.values())
