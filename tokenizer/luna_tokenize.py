# luna_tokenize.py

from .Token import *
from .luna_lex import luna_lex
from enum import Enum
from .utils import luna_throw

# Luna's tokenizer is a small state machine with these valid states
class State(Enum):
  IN_NUMBER = "IN_NUMBER"
  IN_SINGLE_QUOTE_STRING = "IN_SINGLE_QUOTE_STRING"
  IN_DOUBLE_QUOTE_STRING = "IN_DOUBLE_QUOTE_STRING"
  IN_COMMENT = "IN_COMMENT"
  IN_NUMBER_AND_IS_FLOAT = "IN_NUMBER_AND_IS_FLOAT"
  IN_KEYWORD = "IN_KEYWORD"
  DEFAULT = "DEFAULT"

# Luna's tokenizer is a small finite state machine.
# It takes a string representing the contents of a .luna file, and tokenizes it into a list of Tokens for the parser.
# tokenize() also handles lexing at the end.
def luna_tokenize(s: str) -> list[Token]:
  s += " " # adding whitespace to EOF helps tokenize numbers at EOF
  tokens = []
  line_number = 1
  seq = ""
  state = State.DEFAULT

  def reset_state():
    nonlocal seq, state
    seq = ""
    state = State.DEFAULT

  i = 0
  while i < len(s):
    c = s[i]

    # Luna only allows "keyboard chracters" in the file.
    # This means strings can only contain "keyboard characters".
    if c not in VALID_CHARS:
      raise SyntaxError(f'Invalid character: {c}')

    if state == State.IN_SINGLE_QUOTE_STRING:
      if c == "'":
        tokens.append(Token(TokenType.STRING, seq, line_number))
        reset_state()
      else:
        seq += c
    elif state == State.IN_DOUBLE_QUOTE_STRING:
      if c == '"':
        tokens.append(Token(TokenType.STRING, seq, line_number))
        reset_state()
      else:
        seq += c
    elif state == State.IN_COMMENT:
      # comments do nothing. a comment ends after newline.
      if c == "\n":
        reset_state()
    # only digits and "." are allowed in a number.
    # "." can only occur one time, and there must be a digit before and after it.
    # "-" will be tokenized separately.
    elif state == State.IN_NUMBER or state == State.IN_NUMBER_AND_IS_FLOAT:
      if c in VALID_ALPHA_CHARS:
        raise SyntaxError(f'Number cannot end with a letter: {seq}{c}')
      elif c not in VALID_NUMBER_CHARS_WITH_PERIOD:
        if seq.endswith("."):
          raise SyntaxError(f'Number cannot end with ".": {seq}')
        tokens.append(Token(
          TokenType.NUMBER,
          float(seq) if state == State.IN_NUMBER_AND_IS_FLOAT else int(seq),
          line_number
        ))
        reset_state()
        continue
      elif c == ".":
        if state == State.IN_NUMBER_AND_IS_FLOAT:
          raise SyntaxError(f'Number cannot contain two ".": {seq + "."}')
        seq += c
        state = State.IN_NUMBER_AND_IS_FLOAT
      else:
        seq += c
    # a keyword can be a reserved Luna keyword, or a variable name.
    elif state == State.IN_KEYWORD:
      # single-character symbol keywords are immediately matched.
      # multi-character operators are matched in lexing.
      # multi-character keywords are tokenized as names, and handled in parsing
      if len(seq) == 1 and seq in KEYWORD_TO_TOKEN_TYPE_MAP:
        tokens.append(Token(KEYWORD_TO_TOKEN_TYPE_MAP.get(seq), None, line_number))
        reset_state()
        continue
      elif c in VALID_NAME_CHARS:
        seq += c
      else:
        if seq[0] == VALID_NUMBER_CHARS:
          luna_throw(f"Identifer name must begin with letter or underscore, and can only contain letters, underscores, and numbers. Got: {seq}")
        tokens.append(Token(TokenType.NAME, seq, line_number))
        reset_state()
        continue
    # in default state, either skip whitespace, or enter a valid state.
    elif state == State.DEFAULT:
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
        raise SyntaxError(f'Invalid character outside of string: {c}')

    # "\n" increments line number
    if c == "\n":
      if state != State.IN_SINGLE_QUOTE_STRING and state != State.IN_DOUBLE_QUOTE_STRING:
        tokens.append(Token(TokenType.NEWLINE, None, line_number))
      line_number += 1

    i += 1

  if state not in (State.DEFAULT, State.IN_COMMENT):
    raise SyntaxError(f'Invalid sequence found at end of file: {seq}')

  return luna_lex(tokens)
