# test_tokenizer.py

import pytest
from ..luna_tokenize import luna_tokenize
from ..Token import *
from common.Trace import Trace

t = Trace("", 1, 1)
nl = TokenNewline(None, t)

def test_tokenize_empty_file():
  assert luna_tokenize("") == [nl]

def test_tokenize_number():
  assert luna_tokenize("3") == [TokenNumber(3, t), nl]
  assert luna_tokenize("33") == [TokenNumber(33, t), nl]
  assert luna_tokenize("03") == [TokenNumber(3, t), nl]
  assert luna_tokenize("33.3") == [TokenNumber(33.3, t), nl]
  with pytest.raises(Exception):
    luna_tokenize("33.3.")
  with pytest.raises(Exception):
    luna_tokenize("3.")
  with pytest.raises(Exception):
    luna_tokenize("3.3.3")
  with pytest.raises(Exception):
    luna_tokenize("33abc")

def test_tokenize_string():
  all_valid_chars_string = (
    "abcdefghijklmnopqrstuvwxyz1234567890`~!@#$%^&*()_+-=[]{}|;:\",<.>/? \n"
  )
  assert luna_tokenize(f"'{all_valid_chars_string}'") == [
    TokenString(all_valid_chars_string, t),
    nl,
  ]
  assert luna_tokenize("''") == [TokenString("", t), nl]
  assert luna_tokenize('""') == [TokenString("", t), nl]
  assert luna_tokenize('"double quote string"') == [
    TokenString("double quote string", t),
    nl,
  ]
  assert luna_tokenize("'single quote string'") == [
    TokenString("single quote string", t),
    nl,
  ]
  assert luna_tokenize("'='") == [TokenString("=", t), nl]
  assert luna_tokenize("'CaPs'") == [TokenString("CaPs", t), nl]
  assert luna_tokenize("'three\nline\nstring'") == [
    TokenString("three\nline\nstring", t),
    nl,
  ]
  with pytest.raises(Exception):
    luna_tokenize("'unclosedstring")
  with pytest.raises(Exception):
    luna_tokenize("unclosedstring'")

def test_tokenize_name():
  assert luna_tokenize("abc") == [TokenName("abc", t), nl]
  assert luna_tokenize("_abc") == [TokenName("_abc", t), nl]
  with pytest.raises(Exception):
    luna_tokenize("3invalidNAME")

def test_tokenize_keyword():
  assert luna_tokenize("=") == [TokenEquals(None, t), nl]
  assert luna_tokenize("true") == [TokenName("true", t), nl]
  assert luna_tokenize("false") == [TokenName("false", t), nl]
  assert luna_tokenize("==+") == [
    TokenEquals(None, t),
    TokenEquals(None, t),
    TokenPlus(None, t),
    nl,
  ]
  with pytest.raises(Exception):
    luna_tokenize("@")

def test_tokenize_keyword_vs_name():
  assert luna_tokenize("trueabc") == [TokenName("trueabc", t), nl]
  assert luna_tokenize("true1") == [TokenName("true1", t), nl]
  assert luna_tokenize("CaPs") == [TokenName("CaPs", t), nl]

s = "-> x -2 * (3 - 4.5)"
expected = [
  TokenAccessorSet(None, t),
  TokenName("x", t),
  TokenMinus(None, t),
  TokenNumber(2, t),
  TokenTimes(None, t),
  TokenParenOpen(None, t),
  TokenNumber(3, t),
  TokenMinus(None, t),
  TokenNumber(4.5, t),
  TokenParenClose(None, t),
  nl,
]

def test_tokenize_composite_one_line():
  assert luna_tokenize(s) == expected

def test_tokenize_composite_one_line_no_spaces():
  assert luna_tokenize(s.replace(" ", "")) == expected

def test_tokenize_multiline():
  assert luna_tokenize("3\n3") == [
    TokenNumber(3, t),
    TokenNewline(None, t),
    TokenNumber(3, t),
    nl,
  ]

def test_tokenize_composite_more_cases():
  assert luna_tokenize("abc+def") == [
    TokenName("abc", t),
    TokenPlus(None, t),
    TokenName("def", t),
    nl,
  ]

def test_tokenize_comment_multiline():
  assert luna_tokenize("#comment\n3\n#comment\n3#comment") == [
    TokenNewline(None, t),
    TokenNumber(3, t),
    TokenNewline(None, t),
    TokenNewline(None, t),
    TokenNumber(3, t),
    nl,
  ]
