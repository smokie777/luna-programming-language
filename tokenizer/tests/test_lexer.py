# test_lexer.py

import pytest

from ..luna_lex import luna_lex
from ..Token import *
from common.Trace import placeholder_trace as t

nl = TokenNewline(None, t)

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
  tokens = [first(None, t), second(None, t)]
  assert luna_lex(tokens, "test_lexer") == [combined(None, t), nl]

def test_lex_preserves_unmerged_tokens():
  tokens = [TokenName("x", t), TokenMinus(None, t)]
  assert luna_lex(tokens, "test_lexer") == [*tokens, nl]

def test_lex_empty_input():
  assert luna_lex([], "test_lexer") == [nl]
