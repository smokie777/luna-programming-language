# arithmetic.py

from .interpreter_types import Lv, LunaMap, LvPrimitive
from .typeutils import *
from .equals import luna_equals
from .utils import luna_throw
from math import trunc
from .LunaMap import LunaMap
from .expressions import EvalExpr
from typing import cast

# Returns the falsey value associated with the given value's type
def luna_to_falsey_value(v: EvalExpr) -> str|bool|int|list:
  match v:
    case str():
      return ""
    case bool():
      return False
    case int() | float():
      return 0
    case list():
      return []
    case _:
      luna_throw(f'no falsey value exists for: {v}')

# Returns the inverse of a value.
def luna_inverse(v: EvalExpr) -> Lv:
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

# Returns a new list or string which is the result of
# removing the sequence b from the end of a.
# Returns a if a does not end with b.
def luna_inverse_concatenate(a: EvalExpr, b: EvalExpr) -> str|list:
  a, b = luna_coerce(a, b)
  if not (isinstance(a, str|list) and isinstance(b, str|list)):
    luna_throw(f'Inverse concatenate can only be performed on strings and lists, got: {a}, {b}')
  if len(a) < len(b) or len(b) == 0:
    return a
  return a[:len(a)-len(b)] if luna_equals(a[-len(b):], b) else a

# Repeats a list or string count times.
# If count is zero, the type of seq is set to its falsey value.
# If count is negative, seq is repeated, the inverted.
def luna_repeat_sequence(seq: str|list, count: int|float) -> str|list:
  count = int(count)
  if count == 0:
    return cast(str|list, luna_to_falsey_value(seq))
  result = seq * abs(count)
  return cast(str|list, luna_inverse(result)) if count < 0 else result 

# Divides a list or string by another list or string, or by a count.
# If dividing by a count, returns the contiguous subsequence repeated exactly count times.
# If dividing by a list or string, returns the count that list or string is repeated.
# Division by zero is not allowed.
# Division must be clean - remainders or float counts are not allowed.
def luna_divide_sequence(seq: list|str, divisor: EvalExpr) -> Lv:
  match divisor:
    case list() | str():
      if type(seq) != type(divisor):
        return seq
      if not len(divisor):
        luna_throw(f'can\'t divide by a falsey value: {divisor}')
      if len(seq) % len(divisor) != 0: # must divide evenly
        return seq
      count = len(seq) // len(divisor)
      if luna_equals(luna_repeat_sequence(divisor, count), seq):
        return count
      inverse_divisor = cast(list|str, luna_inverse(divisor))
      inverse_count = len(seq) // len(inverse_divisor)
      if luna_equals(luna_repeat_sequence(inverse_divisor, inverse_count), seq):
        return inverse_count * -1
      return seq
    case int() | float():
      count_int = int(luna_to_number(divisor))
      if divisor == 0:
        luna_throw(f'can\'t divide by a falsey value: {divisor}')
      abs_count_int = abs(count_int)
      if len(seq) % abs_count_int != 0:
        return seq
      subseq = seq[:len(seq)//abs_count_int]
      if count_int < 0:
        subseq = cast(list|str, luna_inverse(subseq))
      if luna_equals(luna_repeat_sequence(subseq, count_int), seq):
        return subseq
      return seq
  luna_throw(f'can\'t sequence divide {seq} by {divisor}.')
  
# Returns the result of adding b to a.
# Plus is intended to be the inverse of Minus.
# numbers: addition
# strings and lists: concatenation
# booleans: convert up hierarchy to numbers
# maps: add all kv pairs from b to a, overwriting duplicate keys
def luna_plus(a: EvalExpr, b: EvalExpr) -> Lv:
  match a:
    case str():
      match b:
        case str() | bool() | int() | float():
          return a + luna_to_string(b)
        case list():
          return luna_to_list(a) + b
    case bool():
      match b:
        case str():
          return luna_to_string(a) + b
        case bool():
          return luna_to_number(a) + luna_to_number(b)
        case int() | float():
          return luna_to_number(a) + b
        case list():
          return luna_to_list(a) + b
    case int() | float():
      match b:
        case str():
          return luna_to_string(a) + b
        case bool() | int() | float():
          return a + luna_to_number(b)
        case list():
          return luna_to_list(a) + b
    case list():
      match b:
        case str() | bool() | int() | float():
          return a + luna_to_list(b)
        case list():
          return a + b
    case LunaMap():
      match b:
        case LunaMap():
          ret = LunaMap()
          for k, v in a.items():
            ret.set(k, v)
          for k, v in b.items():
            ret.set(k, v)
          return ret
  luna_throw(f'can\'t add {b} to {a}.')

# Returns the result of subtracting b from a.
# Minus is intended to be the inverse of Plus.
# numbers: subtraction
# strings and lists: inverse concatenation
# booleans: convert up hierarchy to numbers
# maps: remove all matching kv pairs
def luna_minus(a: EvalExpr, b: EvalExpr) -> Lv:
  match a:
    case str() | list():
      return luna_inverse_concatenate(a, b)
    case bool():
      match b:
        case str() | list():
          return luna_inverse_concatenate(a, b)
        case bool() | int() | float():
          return luna_to_number(a) - luna_to_number(b)
    case int() | float():
      match b:
        case str() | list():
          return luna_inverse_concatenate(a, b)
        case bool() | int() | float():
          return a - luna_to_number(b)
    case LunaMap():
      match b:
        case LunaMap():
          ret = LunaMap()
          for k, v in a.items():
            ret.set(k, v)
          for k, v in b.items():
            if ret.containskvp(k, v):
              ret.delete(k)
          return ret
  luna_throw(f'can\'t subtract {b} from {a}.')

# Returns the result of multiplying a with b.
# Times is intended to be the inverse of Divide.
# numbers: multiplication
# strings and lists: sequence repetition (but, list and str can't be multiplied together.)
# booleans: convert up hierarchy to numbers
def luna_times(a: EvalExpr, b: EvalExpr) -> Lv:
  match a:
    case str() | list():
      match b:
        case str() | list():
          luna_throw(f'can\'t multiply strings and lists together. Got: {a}*{b}')
        case bool() | int() | float():
          return luna_repeat_sequence(a, b)
    case bool():
      match b:
        case str() | list():
          return b if a else luna_to_falsey_value(b)
        case bool() | int() | float():
          return luna_to_number(a) * luna_to_number(b)
    case int() | float():
      match b:
        case str() | list():
          return luna_repeat_sequence(b, a)
        case bool() | int() | float():
          return luna_to_number(a) * luna_to_number(b)
  luna_throw(f'can\'t multiply {a} with {b}.')

# Returns the result of dividing a by b
# Divide is intended to be the inverse of Times.
# numbers: division
# strings and lists: sequence repetition count, or sequence that is repeated
# booleans: error, as Times cannot produce a boolean.
def luna_divide(a: EvalExpr, b: EvalExpr) -> Lv:
  if luna_equals(b, luna_to_falsey_value(b)):
    luna_throw(f'falsey divisor is not allowed: {b}')
  match a:
    case str() | list():
      return luna_divide_sequence(a, b)
    case bool():
      luna_throw(f'a boolean cannot be divided. Got: {a}')
    case int() | float():
      match b:
        case str() | list() | bool():
          return a
        case int() | float():
          return a / b
  luna_throw(f'can\'t divide {a} by {b}.')

# Returns the result of a remainder b
# numbers: remainder
# strings and lists: either empty sequence or the whole sequence
# booleans: error, as Times cannot produce a boolean.
def luna_remainder(a: EvalExpr, b: EvalExpr) -> Lv:
  if luna_equals(b, luna_to_falsey_value(b)):
    luna_throw(f'falsey divisor is not allowed: {b}')
  match a:
    case str() | list():
      division_result = luna_divide_sequence(a, b)
      return a if luna_equals(division_result, a) else luna_to_falsey_value(a)
    case bool():
      luna_throw(f'a boolean cannot be divided. Got: {a}')
    case int() | float():
      match b:
        case str() | list() | bool():
          return a
        case int() | float():
          return a - b * trunc(a / b)
  luna_throw(f'can\'t divide {a} by {b}.')

# Returns the result of a to the power of b
# numbers: exponentiation
# strings and lists: error, as sequences can only be multiplied by numbers
# booleans: convert up hierarchy to numbers
def luna_power(a: EvalExpr, b: EvalExpr) -> LvNum:
  match a:
    case bool() | int() | float():
      match b:
        case bool() | int() | float():
          return luna_to_number(a) ** luna_to_number(b)
  luna_throw(f'can\'t raise {a} to the power {b}.')
