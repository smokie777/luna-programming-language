# Token.py

from dataclasses import dataclass, field
from common.Trace import Trace

@dataclass
class Token:
  value: str | int | float | None
  trace: Trace = field(compare=False)
  def __str__(self) -> str:
    return f'{type(self).__name__}(value={self.value})'

@dataclass
class TokenNumber(Token):
  value: int | float

@dataclass
class TokenString(Token):
  value: str

@dataclass
class TokenName(Token):
  value: str

@dataclass
class TokenPlus(Token):
  value: None

@dataclass
class TokenMinus(Token):
  value: None

@dataclass
class TokenTimes(Token):
  value: None

@dataclass
class TokenDivide(Token):
  value: None

@dataclass
class TokenPercent(Token):
  value: None

@dataclass
class TokenEquals(Token):
  value: None

@dataclass
class TokenNotEquals(Token):
  value: None

@dataclass
class TokenParenOpen(Token):
  value: None

@dataclass
class TokenParenClose(Token):
  value: None

@dataclass
class TokenBraceOpen(Token):
  value: None

@dataclass
class TokenBraceClose(Token):
  value: None

@dataclass
class TokenBracketOpen(Token):
  value: None

@dataclass
class TokenBracketClose(Token):
  value: None

@dataclass
class TokenGt(Token):
  value: None

@dataclass
class TokenLt(Token):
  value: None

@dataclass
class TokenGte(Token):
  value: None

@dataclass
class TokenLte(Token):
  value: None

@dataclass
class TokenCaret(Token):
  value: None

@dataclass
class TokenAccessorSet(Token):
  value: None

@dataclass
class TokenAccessorSetGlobal(Token):
  value: None

@dataclass
class TokenIf(Token):
  value: None

@dataclass
class TokenElse(Token):
  value: None

@dataclass
class TokenTernaryIf(Token):
  value: None

@dataclass
class TokenTernaryElse(Token):
  value: None

@dataclass
class TokenOr(Token):
  value: None

@dataclass
class TokenAnd(Token):
  value: None

@dataclass
class TokenExclamation(Token):
  value: None

@dataclass
class TokenQuestion(Token):
  value: None

@dataclass
class TokenInterrobang(Token):
  value: None
  
@dataclass
class TokenDoubleQuestion(Token):
  value: None

@dataclass
class TokenNewline(Token):
  value: None

@dataclass
class TokenComma(Token):
  value: None

@dataclass
class TokenFreeze(Token):
  value: None

@dataclass
class TokenMap(Token):
  value: None

@dataclass
class TokenBacktick(Token):
  value: None

@dataclass
class TokenColon(Token):
  value: None

@dataclass
class TokenAccess(Token):
  value: None

# a mapping of single char tokens to token class.
CHAR_TO_TOKEN: dict[str, type[Token]] = {
  "(": TokenParenOpen,
  ")": TokenParenClose,
  "{": TokenBraceOpen,
  "}": TokenBraceClose,
  "[": TokenBracketOpen,
  "]": TokenBracketClose,
  "+": TokenPlus,
  "-": TokenMinus,
  "*": TokenTimes,
  "/": TokenDivide,
  "%": TokenPercent,
  "^": TokenCaret,
  "=": TokenEquals,
  ">": TokenGt,
  "<": TokenLt,
  "|": TokenOr,
  "&": TokenAnd,
  "!": TokenExclamation,
  "?": TokenQuestion,
  ",": TokenComma,
  "`": TokenBacktick,
  ":": TokenColon,
  "\\": TokenAccess,
}
TOKEN_TO_CHAR: dict[type[Token], str] = {
  v: k for k, v in CHAR_TO_TOKEN.items()
}

# a mapping of all multi-token sequences that compile to a single token.
TOKEN_COMBO_TO_TOKEN: dict[tuple[type[Token], ...], type[Token]] = {
  (TokenMinus, TokenGt): TokenAccessorSet,
  (TokenEquals, TokenGt): TokenAccessorSetGlobal,
  (TokenGt, TokenGt): TokenTernaryIf,
  (TokenExclamation, TokenGt): TokenTernaryElse,
  (TokenExclamation, TokenQuestion): TokenInterrobang,
  (TokenQuestion, TokenQuestion): TokenDoubleQuestion,
  (TokenGt, TokenEquals): TokenGte,
  (TokenLt, TokenEquals): TokenLte,
  (TokenExclamation, TokenEquals): TokenNotEquals,
  (TokenLt, TokenGt): TokenFreeze,
}

LOWERCASE_LETTERS = "abcdefghijklmnopqrstuvwxyz"
VALID_ALPHA_CHARS = frozenset(LOWERCASE_LETTERS + LOWERCASE_LETTERS.upper())
VALID_NUMBER_CHARS = frozenset("1234567890")
VALID_NUMBER_CHARS_WITH_PERIOD = VALID_NUMBER_CHARS | {"."}
VALID_SYMBOL_CHARS = frozenset(r"`~!@#$%^&*()_+-=[]{}|;:'\",<.>/?\\")
VALID_WHITESPACE_CHARS = frozenset(" \n")
VALID_CHARS = VALID_ALPHA_CHARS | VALID_NUMBER_CHARS | VALID_SYMBOL_CHARS | VALID_WHITESPACE_CHARS
VALID_NAME_CHARS = frozenset("_") | VALID_ALPHA_CHARS | VALID_NUMBER_CHARS
VALID_KEYWORD_CHARS = frozenset("".join(CHAR_TO_TOKEN)) | VALID_NAME_CHARS
