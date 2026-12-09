# test_lexer.py

import pytest

from ..luna_lex import luna_lex
from ..Token import *

@pytest.mark.parametrize(("first", "second", "combined"), [
  (TokenMinus, TokenGt, TokenAccessorSet),
  (TokenEquals, TokenGt, TokenAccessorSetGlobal),
  (TokenGt, TokenGt, TokenTernaryIf),
  (TokenExclamation, TokenGt, TokenTernaryElse),
  (TokenGt, TokenEquals, TokenGte),
  (TokenLt, TokenEquals, TokenLte),
  (TokenExclamation, TokenEquals, TokenNotEquals),
  (TokenLt, TokenGt, TokenFreeze),
])

def test_lex_combines_operator_pairs(first, second, combined):
  tokens = [first(None, 1), second(None, 1)]
  print(luna_lex(tokens))
  assert luna_lex(tokens) == [
    combined(None, 1),
    TokenNewline(None, 2),
  ]

def test_lex_preserves_unmerged_tokens():
  tokens = [TokenName("x", 1), TokenMinus(None, 1)]
  assert luna_lex(tokens) == [*tokens, TokenNewline(None, 2)]

def test_lex_empty_input():
  assert luna_lex([]) == [TokenNewline(None, 1)]
