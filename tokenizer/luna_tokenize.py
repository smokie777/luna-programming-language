# luna_tokenize.py

from .Token import *
from .luna_lex import luna_lex
from enum import Enum
from common.error_handling import LunaTokenizerError

# state describes what syntax type is currently being processed
class State(Enum):
  IN_NUMBER = "IN_NUMBER"
  IN_SINGLE_QUOTE_STRING = "IN_SINGLE_QUOTE_STRING"
  IN_DOUBLE_QUOTE_STRING = "IN_DOUBLE_QUOTE_STRING"
  IN_COMMENT = "IN_COMMENT"
  IN_NUMBER_AND_IS_FLOAT = "IN_NUMBER_AND_IS_FLOAT"
  IN_KEYWORD = "IN_KEYWORD"
  DEFAULT = "DEFAULT"

# Luna's tokenizer is a finite state machine.
# It takes a string representing the contents of a .luna file,
# and tokenizes it into a list of Tokens for the parser.
# tokenize() also does a second lexing pass at the end.
def luna_tokenize(s: str, filename: str = "???") -> list[Token]:
  s += " " # adding whitespace to EOF helps tokenize numbers at EOF
  tokens: list[Token] = []
  line_number = 1
  col_number = 1
  seq = ""
  state = State.DEFAULT

  def reset_state():
    nonlocal seq, state
    seq = ""
    state = State.DEFAULT

  i = 0

  while i < len(s):
    c = s[i]

    # .luna files may only contain "keyboard chracters".
    if c not in VALID_CHARS:
      raise LunaTokenizerError(f'Invalid character: {c}')

    if state == State.IN_SINGLE_QUOTE_STRING:
      if c == "'":
        tokens.append(TokenString(seq, Trace(filename, line_number, col_number)))
        reset_state()
      else:
        seq += c
    elif state == State.IN_DOUBLE_QUOTE_STRING:
      if c == '"':
        tokens.append(TokenString(seq, Trace(filename, line_number, col_number)))
        reset_state()
      else:
        seq += c
    elif state == State.IN_COMMENT:
      # comments do nothing. a comment ends after newline.
      if c == "\n":
        reset_state()
    elif state == State.IN_NUMBER or state == State.IN_NUMBER_AND_IS_FLOAT:
      # only digits and "." are allowed in a number.
      # "." can only occur one time, and there must be a digit before and after it.
      # "-" will be tokenized separately.
      if c in VALID_ALPHA_CHARS:
        raise LunaTokenizerError(f'Number cannot end with a letter: {seq}{c}')
      elif c not in VALID_NUMBER_CHARS_WITH_PERIOD:
        if seq.endswith("."):
          raise LunaTokenizerError(f'Number cannot end with ".": {seq}')
        tokens.append(TokenNumber(
          float(seq) if state == State.IN_NUMBER_AND_IS_FLOAT else int(seq),
          Trace(filename, line_number, col_number)
        ))
        reset_state()
        continue
      elif c == ".":
        if state == State.IN_NUMBER_AND_IS_FLOAT:
          raise LunaTokenizerError(f'Number cannot contain two ".": {seq + "."}')
        seq += c
        state = State.IN_NUMBER_AND_IS_FLOAT
      else:
        seq += c
    elif state == State.IN_KEYWORD:
      # a keyword can be a reserved Luna keyword, or a variable name.
      # single-character symbol keywords are immediately matched.
      # multi-character operators are matched in a second lexing pass.
      # multi-character keywords are tokenized as names, and handled in parsing
      if len(seq) == 1 and seq in CHAR_TO_TOKEN:
        tokens.append(CHAR_TO_TOKEN[seq](None, Trace(filename, line_number, col_number)))
        reset_state()
        continue
      elif c in VALID_NAME_CHARS:
        seq += c
      else:
        if seq[0] == VALID_NUMBER_CHARS:
          raise LunaTokenizerError(f"Identifer name must begin with letter or underscore, and can only contain letters, underscores, and numbers. Got: {seq}")
        tokens.append(TokenName(seq, Trace(filename, line_number, col_number)))
        reset_state()
        continue
    elif state == State.DEFAULT:
      # in default state, either skip whitespace, or enter a valid state.
      if c in VALID_WHITESPACE_CHARS:
        pass
      elif c == "#":
        state = State.IN_COMMENT
      elif c == "'":
        state = State.IN_SINGLE_QUOTE_STRING
      elif c == '"':
        state = State.IN_DOUBLE_QUOTE_STRING
      elif c in VALID_NUMBER_CHARS:
        state = State.IN_NUMBER
        seq += c
      elif c in VALID_KEYWORD_CHARS:
        state = State.IN_KEYWORD
        seq += c
      else:
        raise LunaTokenizerError(f'Invalid character outside of string: {c}')

    if c == "\n":
      if state != State.IN_SINGLE_QUOTE_STRING and state != State.IN_DOUBLE_QUOTE_STRING:
        tokens.append(TokenNewline(None, Trace(filename, line_number, col_number)))
      line_number += 1
      col_number = 1
    else:
      col_number += 1

    i += 1

  if state not in (State.DEFAULT, State.IN_COMMENT):
    raise LunaTokenizerError(f'Invalid sequence found at end of file: {seq}')

  return luna_lex(tokens, filename)
