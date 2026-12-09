# test_tokenizer.py

import pytest
from ..luna_tokenize import luna_tokenize
from ..Token import *

# helper for the newline at the end of every tokenize()
def nl(line_number):
  return TokenNewline(None, line_number)

def test_tokenize_empty_file():
  assert luna_tokenize("") == [nl(1)]

def test_tokenize_number():
  assert luna_tokenize("3") == [TokenNumber(3, 1), nl(2)]
  assert luna_tokenize("33") == [TokenNumber(33, 1), nl(2)]
  assert luna_tokenize("03") == [TokenNumber(3, 1), nl(2)]
  assert luna_tokenize("33.3") == [TokenNumber(33.3, 1), nl(2)]
  with pytest.raises(Exception):
    luna_tokenize("33.3.")
  with pytest.raises(Exception):
    luna_tokenize("3.")
  with pytest.raises(Exception):
    luna_tokenize("3.3.3")
  with pytest.raises(Exception):
    luna_tokenize("33abc")

def test_tokenize_string():
  # for now, Luna does not allow single quotes in a string.
  # also, because there is a \n in the string, the line count will be incremented.
  all_valid_chars_string = "abcdefghijklmnopqrstuvwxyz1234567890`~!@#$%^&*()_+-=[]{}|;:\",<.>/? \n"
  assert luna_tokenize(f'\'{all_valid_chars_string}\'') == [
    TokenString(all_valid_chars_string, 2),
    nl(3)
  ]
  assert luna_tokenize("''") == [TokenString("", 1), nl(2)]
  assert luna_tokenize('""') == [TokenString("", 1), nl(2)]
  assert luna_tokenize('"double quote string"') == [TokenString("double quote string", 1), nl(2)]
  assert luna_tokenize("'single quote string'") == [TokenString("single quote string", 1), nl(2)]
  assert luna_tokenize("'='") == [TokenString("=", 1), nl(2)]
  assert luna_tokenize("'CaPs'") == [TokenString("CaPs", 1), nl(2)]
  assert luna_tokenize("'three\nline\nstring'") == [TokenString("three\nline\nstring", 3), nl(4)]
  with pytest.raises(Exception):
    luna_tokenize("'unclosedstring")
  with pytest.raises(Exception):
    luna_tokenize("unclosedstring'")

def test_tokenize_name():
  assert luna_tokenize("abc") == [TokenName("abc", 1), nl(2)]
  assert luna_tokenize("_abc") == [TokenName("_abc", 1), nl(2)]
  with pytest.raises(Exception):
    luna_tokenize("3invalidNAME")

def test_tokenize_keyword():
  assert luna_tokenize("=") == [TokenEquals(None, 1), nl(2)]
  assert luna_tokenize("true") == [TokenName("true", 1), nl(2)]
  assert luna_tokenize("false") == [TokenName("false", 1), nl(2)]
  assert luna_tokenize("==+") == [
    TokenEquals(None, 1),
    TokenEquals(None, 1),
    TokenPlus(None, 1),
    nl(2)
  ]
  with pytest.raises(Exception):
    luna_tokenize("@")

def test_tokenize_keyword_vs_name():
  assert luna_tokenize("trueabc") == [TokenName("trueabc", 1), nl(2)]
  assert luna_tokenize("true1") == [TokenName("true1", 1), nl(2)]
  assert luna_tokenize("CaPs") == [TokenName("CaPs", 1), nl(2)]
s = "-> x -2 * (3 - 4.5)"
expected = [
  TokenAccessorSet(None, 1),
  TokenName("x", 1),
  TokenMinus(None, 1),
  TokenNumber(2, 1),
  TokenTimes(None, 1),
  TokenParenOpen(None, 1),
  TokenNumber(3, 1),
  TokenMinus(None, 1),
  TokenNumber(4.5, 1),
  TokenParenClose(None, 1),
  nl(2)
]
def test_tokenize_composite_one_line():
  assert luna_tokenize(s) == expected

def test_tokenize_composite_one_line_no_spaces():
  assert luna_tokenize(s.replace(" ", "")) == expected

def test_tokenize_multiline():
  assert luna_tokenize("3\n3") == [
    TokenNumber(3, 1),
    TokenNewline(None, 1),
    TokenNumber(3, 2),
    nl(3)
  ]

def test_tokenize_composite_more_cases():###
  assert luna_tokenize("abc+def") == [
    TokenName("abc", 1),
    TokenPlus(None, 1),
    TokenName("def", 1),
    nl(2)
  ]

def test_tokenize_comment_multiline():
  assert luna_tokenize("#comment\n3\n#comment\n3#comment") == [
    TokenNewline(None, 1),
    TokenNumber(3, 2),
    TokenNewline(None, 2),
    TokenNewline(None, 3),
    TokenNumber(3, 4),
    nl(5)
  ]
