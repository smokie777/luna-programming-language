# luna_lex.py

from .Token import TOKEN_COMBO_TO_TOKEN, Token, TokenNewline
from common.Trace import Trace

# lexes multi-token sequences into single tokens.
# example: [-, >] becomes [ACCESSORSET] instead of [MINUS, GT]
def luna_lex(tokens: list[Token], filename: str) -> list[Token]:
  ret: list[Token] = []
  idx = 0

  # attempts to compile a multi-token sequence into a single token.
  # returns true if successful, false if not.
  def lex_token_combo(
    match_classes: tuple[type[Token], ...],
    target_class: type[Token]
  ) -> bool:
    nonlocal idx
    if idx >= len(tokens) - (len(match_classes) - 1):
      # can't match due to out of bounds
      return False
    for match_idx in range(len(match_classes)):
      if type(tokens[idx + match_idx]) != match_classes[match_idx]:
        return False
    ret.append(target_class(None, tokens[idx].trace))
    idx += len(match_classes)
    return True

  while idx < len(tokens):
    if any(lex_token_combo(k, v) for k, v in TOKEN_COMBO_TO_TOKEN.items()):
      # at each idx, check for a replacement
      continue
    else:
      # if no replacement, keep the original token.
      ret.append(tokens[idx])
      idx += 1

  # put newline at end of file for easier parsing
  ret.append(TokenNewline(
    None,
    Trace(
      filename,
      ret[-1].trace.line_number + 1 if len(ret) else 1,
      1
    )
  ))

  return ret
