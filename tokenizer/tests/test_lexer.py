# test_lexer.py

import pytest

from ..luna_lex import luna_lex
from ..Token import Token, TokenType as T

@pytest.mark.parametrize(("first", "second", "combined"), [
  (T.MINUS, T.GT, T.ACCESSORSET),
  (T.EQUALS, T.GT, T.ACCESSORSET_GLOBAL),
  (T.GT, T.GT, T.TERNARY_IF),
  (T.EXCLAMATION, T.GT, T.TERNARY_ELSE),
  (T.GT, T.EQUALS, T.GTE),
  (T.LT, T.EQUALS, T.LTE),
  (T.EXCLAMATION, T.EQUALS, T.NOTEQUALS),
  (T.LT, T.GT, T.FREEZE),
])

def test_lex_combines_operator_pairs(first, second, combined):
  tokens = [Token(first, None, 1), Token(second, None, 1)]
  print(luna_lex(tokens))
  assert luna_lex(tokens) == [
    Token(combined, None, 1),
    Token(T.NEWLINE, None, 2),
  ]

def test_lex_preserves_unmerged_tokens():
  tokens = [Token(T.NAME, "x", 1), Token(T.MINUS, None, 1)]
  assert luna_lex(tokens) == [*tokens, Token(T.NEWLINE, None, 2)]

def test_lex_empty_input():
  assert luna_lex([]) == [Token(T.NEWLINE, None, 1)]
