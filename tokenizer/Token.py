# Token.py

from dataclasses import dataclass
from enum import StrEnum

# A Luna Token must have one of these types.
# Multi-character tokens like "->" are separated into two tokens: "-" and ">"
class TokenType(StrEnum):
  NUMBER = "NUMBER"
  STRING = "STRING"
  NAME = "NAME"
  PLUS = "PLUS"
  MINUS = "MINUS"
  TIMES = "TIMES"
  DIVIDE = "DIVIDE"
  PERCENT = "PERCENT"
  EQUALS = "EQUALS"
  NOTEQUALS = "NOTEQUALS"
  PAREN_OPEN = "PAREN_OPEN"
  PAREN_CLOSE = "PAREN_CLOSE"
  BRACE_OPEN = "BRACE_OPEN"
  BRACE_CLOSE = "BRACE_CLOSE"
  BRACKET_OPEN = "BRACKET_OPEN"
  BRACKET_CLOSE = "BRACKET_CLOSE"
  GT = "GT"
  LT = "LT"
  GTE = "GTE"
  LTE = "LTE"
  CARET = "CARET"
  ACCESSORSET = "ACCESSORSET"
  ACCESSORSET_GLOBAL = "ACCESSORSET_GLOBAL" 
  IF = "IF"
  ELSE = "ELSE"
  TERNARY_IF = "TERNARY_IF"
  TERNARY_ELSE = "TERNARY_ELSE"
  OR = "OR"
  AND = "AND"
  EXCLAMATION = "EXCLAMATION"
  NEWLINE = "NEWLINE"
  COMMA = "COMMA"
  FREEZE = "FREEZE"
  MAP = "MAP"
  BACKTICK = "BACKTICK"
  COLON = "COLON"
  ACCESS = "ACCESS"

# a map of singular tokens to their token type.
CHAR_TO_TOKEN_TYPE_MAP = {
  "(": TokenType.PAREN_OPEN,
  ")": TokenType.PAREN_CLOSE,
  "{": TokenType.BRACE_OPEN,
  "}": TokenType.BRACE_CLOSE,
  "[": TokenType.BRACKET_OPEN,
  "]": TokenType.BRACKET_CLOSE,
  "+": TokenType.PLUS,
  "-": TokenType.MINUS,
  "*": TokenType.TIMES,
  "/": TokenType.DIVIDE,
  "%": TokenType.PERCENT,
  "^": TokenType.CARET,
  "=": TokenType.EQUALS,
  ">": TokenType.GT,
  "<": TokenType.LT,
  "|": TokenType.OR,
  "&": TokenType.AND,
  "!": TokenType.EXCLAMATION,
  ",": TokenType.COMMA,
  "`": TokenType.BACKTICK,
  ":": TokenType.COLON,
  "\\": TokenType.ACCESS,
}

# a mapping of all multi-token sequences that compile to a single token.
TOKEN_COMBO_MAP = {
  (TokenType.MINUS, TokenType.GT): TokenType.ACCESSORSET,
  (TokenType.EQUALS, TokenType.GT): TokenType.ACCESSORSET_GLOBAL,
  (TokenType.GT, TokenType.GT): TokenType.TERNARY_IF,
  (TokenType.EXCLAMATION, TokenType.GT): TokenType.TERNARY_ELSE,
  (TokenType.GT, TokenType.EQUALS): TokenType.GTE,
  (TokenType.LT, TokenType.EQUALS): TokenType.LTE,
  (TokenType.EXCLAMATION, TokenType.EQUALS): TokenType.NOTEQUALS,
  (TokenType.LT, TokenType.GT): TokenType.FREEZE,
}

lowercase_letters = "abcdefghijklmnopqrstuvwxyz"
VALID_ALPHA_CHARS = frozenset(lowercase_letters + lowercase_letters.upper())
VALID_NUMBER_CHARS = frozenset("1234567890")
VALID_NUMBER_CHARS_WITH_PERIOD = VALID_NUMBER_CHARS | {"."}
VALID_SYMBOL_CHARS = frozenset(r"`~!@#$%^&*()_+-=[]{}|;:'\",<.>/?\\")
VALID_WHITESPACE_CHARS = frozenset(" \n")
VALID_CHARS = VALID_ALPHA_CHARS | VALID_NUMBER_CHARS | VALID_SYMBOL_CHARS | VALID_WHITESPACE_CHARS
VALID_NAME_CHARS = frozenset("_") | VALID_ALPHA_CHARS | VALID_NUMBER_CHARS
VALID_KEYWORD_CHARS = frozenset("".join(CHAR_TO_TOKEN_TYPE_MAP)) | VALID_NAME_CHARS

@dataclass
class Token:
  type: TokenType
  value: str | int | float | None
  line_number: int
