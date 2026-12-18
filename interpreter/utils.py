# utils.py

from common.error_handling import LunaInterpreterError

# Clamp a number between a min_val and a max_val
def clamp(n: int, min_val: int, max_val: int) -> int:
  if max_val < min_val:
    temp = max_val
    max_val = min_val
    min_val = temp
  return max(min_val, min(n, max_val))

# mutate a list of args to have an exact number of args.
# if too few args are provided, missing args become None.
# if too many args are provided, throws.
def mutate_exact_num_args(
  args: list,
  exact_num_args: int,
  description: str
) -> None:
  if len(args) > exact_num_args:
    raise LunaInterpreterError(f'{description} takes {exact_num_args} args, got: {len(args)}')
  while len(args) < exact_num_args:
    args.append(None)
