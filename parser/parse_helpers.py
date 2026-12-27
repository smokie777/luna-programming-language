# parse_helpers.py

from collections.abc import Callable
from tokenizer.Token import *
from interpreter.expressions import *
from .ParserState import ParserState
from common.error_handling import LunaParserError

def parse_single_op_chain(
  p: ParserState,
  next_parse_fn: Callable,
  op_token_class: type[Token],
  ast_node_constructor: type[Some | All | Exponent]
):
  nodes = [next_parse_fn()]
  while p.check(op_token_class):
    p.consume_current_and_newlines()
    nodes.append(next_parse_fn())
  return nodes[0] if len(nodes) == 1 else ast_node_constructor(nodes)

def parse_multi_op_chain(
  p: ParserState,
  next_parse_fn: Callable,
  op_token_type_map: dict,
  ast_node_constructor: type[EqualityChain | AdditionChain | MultiplicationChain]
):
  items = [next_parse_fn()]
  operators = []
  while not p.is_finished() and type(p.current()) in op_token_type_map:
    operators.append(op_token_type_map[type(p.current())])
    p.consume_current_and_newlines()
    items.append(next_parse_fn())
  return items[0] if len(items) == 1 else ast_node_constructor(items, operators)

# parse a comma-separated sequence.
# returns [] if sequence is empty.
# trailing comma after final element is allowed.
# allows newlines after commas only if newline isn't termination token.
# newlines aren't allowed between elements and commas.
def parse_comma_sep_seq(
  p: ParserState,
  parse_fn: Callable,
  opening_token_class: type[Token] | None,
  termination_token_class: type[Token],
  min_items: int = 0,
  max_items: int | None = None
) -> list[EvalExpr]:
  if opening_token_class:
    if p.check(opening_token_class):
      p.consume()
      if not termination_token_class is TokenNewline:
        p.consume_newlines()
    else:
      raise LunaParserError(f'This comma-separated sequence must open with {TOKEN_TO_CHAR[opening_token_class]}, got: {p.current()}')
  nodes = []
  while not p.check(termination_token_class):
    nodes.append(parse_fn())
    if max_items is not None and len(nodes) > max_items:
      raise LunaParserError(f'This comma-separated sequence may not contain more than {max_items} items.')
    if p.check(TokenComma):
      p.consume()
      if not termination_token_class is TokenNewline:
        p.consume_newlines()
    else:
      if not termination_token_class is TokenNewline:
        p.consume_newlines()
      break
  if len(nodes) < min_items:
    raise LunaParserError(f'This comma-separated sequence requires minimum {min_items} items, got: {len(nodes)}')
  if not p.check(termination_token_class):
    raise LunaParserError(f'Unexpected token in comma-separated sequence: {p.current()}')
  if not p.check(TokenNewline):
    p.consume()
  return nodes
