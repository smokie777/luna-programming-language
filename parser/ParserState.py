# ParserState.py

from tokenizer.Token import Token, TokenNewline
from common.error_handling import LunaParserError

# Shared state management class to be used in parsing.
# One instance to be reused across all parsing helpers
class ParserState():
  def __init__(
    self,
    tokens: list[Token]
  ):
    self.tokens = tokens
    self.idx = 0

  # Check whether parsing is finished
  def is_finished(self):
    return self.idx >= len(self.tokens)

  # Check whether the current token belongs to the given class.
  def check(self, token_class: type[Token]) -> bool:
    return (
      not self.is_finished()
      and isinstance(self.tokens[self.idx], token_class)
    )

  # get the current token
  def current(self) -> Token:
    if self.is_finished():
      raise LunaParserError(f'Unexpected end of file')
    return self.tokens[self.idx]

  # consume the current token
  def consume(self):
    if self.is_finished():
      raise LunaParserError(f'Unexpected end of file')
    self.idx += 1

  # consume all newlines starting at the current token
  def consume_newlines(self):
    while self.check(TokenNewline):
      self.consume()

  # consume the current token, and all newlines after it
  def consume_current_and_newlines(self):
    self.consume()
    self.consume_newlines()
