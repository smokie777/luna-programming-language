# luna_lex.py

from .Token import *

# lexes multi-token sequences into single tokens.
# example: [-, >] becomes [ACCESSORSET] instead of [MINUS, GT]
def luna_lex(tokens:list[Token]) -> list[Token]:
  ret = []
  idx = 0

  # attempts to match and compile a multi-token sequence into a single token.
  # returns true if successful, false if not.
  def lex_token_combo(match_seq:tuple[TokenType], target:TokenType) -> bool:
    nonlocal idx
    if idx >= len(tokens) - (len(match_seq) - 1):
      return False # can't match due to out of bounds
    for match_seq_idx, _ in enumerate(match_seq):
      if tokens[idx + match_seq_idx].type != match_seq[match_seq_idx]:
        return False
    ret.append(Token(target, None, tokens[idx].line_number))
    idx += len(match_seq)
    return True

  while idx < len(tokens):
    if any(lex_token_combo(k, v) for k, v in TOKEN_COMBO_MAP.items()):
      continue
    else:
      ret.append(tokens[idx])
      idx += 1

  # put newline at end of file for easier parsing
  last_line_number = ret[-1].line_number if len(ret) else 0
  ret.append(Token(TokenType.NEWLINE, None, last_line_number + 1))

  return ret
