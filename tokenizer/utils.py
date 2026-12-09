# utils.py

from typing import NoReturn

def luna_throw(message: str) -> NoReturn:
  raise Exception(f'[LUNA TOKENIZER ERROR] {message}')
