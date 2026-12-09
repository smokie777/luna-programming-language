# utils.py

def luna_throw(message: str):
  raise Exception(f'[LUNA INTERPRETER ERROR] {message}')

# Returns the inverse of a value.
def luna_inverse(v):
  from .LunaMap import LunaMap
  match v:
    case str():
      return v[::-1]
    case bool():
      return not v
    case int() | float():
      return v * -1
    case list():
      return v[::-1]
    case LunaMap():
      ret = LunaMap()
      for key, value in v.items():
        if ret.containskey(value):
          luna_throw(f'map can\'t have a duplicate key: {value}')
        ret.set(value, key)
      return ret
    case _:
      luna_throw(f'can\'t call inverse on: {v}')

# Clamp a number between a min_val and a max_val
def clamp(n: int|float, min_val:int|float, max_val:int|float):
  if max_val < min_val:
    temp = max_val
    max_val = min_val
    min_val = temp
  return max(min_val, min(n, max_val))

# mutate a list of args to have an exact number of args,
# filling in missing args with None.
def mutate_exact_num_args(
  args: list,
  exact_num_args: int,
  description: str
) -> list:
  if len(args) > exact_num_args:
    luna_throw(f'{description} takes {exact_num_args} args, got: {len(args)}')
  while len(args) < exact_num_args:
    args.append(None)
