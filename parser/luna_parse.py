# luna_parse.py

from collections.abc import Callable
from tokenizer.Token import *
from interpreter.expressions import *
from interpreter.interpreter_types import EvalExpr
from interpreter.LunaVoid import luna_void
from common.error_handling import LunaParserError
from common.mappings import TOKEN_TO_EQUALITY_OP, TOKEN_TO_ADDITION_OP, TOKEN_TO_MULTIPLICATION_OP, TOKEN_TO_ARITHMETIC_EXPR
from common.constants import ReservedKeywords, RESERVED_KEYWORDS_SET, BUILTIN_KEYWORDS_SET
from common.luna_filesystem import LUNA_STANDARD_LIBRARY_FILENAMES
from .ParserState import ParserState
from .parse_helpers import parse_single_op_chain, parse_multi_op_chain, parse_comma_sep_seq

# A recursive descent parser which takes a 1-D list of tokens and returns an AST of Expressions.
# invariants:
# 1. a parse_ method should only be called if the token at idx could be the expected token. 
# 2. a parse_ method should only consume tokens that belong to it.
# 3. multi-line exprs are only allowed if the non-terminal lines are incomplete expressions.
#    in other words, \n following a valid expr on the same line should not change the expr's meaning.
def luna_parse(
  tokens: list[Token],
  should_suppress_warnings: bool=False,
  on_import: Callable[[str], None] | None = None
) -> EvalExpr:
  p = ParserState(tokens)

  if p.is_finished():
    return Program([])

  # START OF RECURSIVE DESCENT CHAIN
  
  def parse_file() -> Program:
    nodes = []
    while True:
      p.consume_newlines()
      if p.is_finished(): # check for EOF
        break
      nodes.append(parse_expr())
      if p.check(TokenNewline):
        continue
      raise LunaParserError(f'Unexpected token at end of expression in File: {p.current()}')
    return Program(nodes)

  def parse_expr():
    return parse_error_coalescing()

  def parse_error_coalescing():
    left = parse_void_coalescing()
    if p.check(TokenInterrobang):
      p.consume_current_and_newlines()
      right = parse_void_coalescing()
      return ErrorCoalescing(left, right)
    return left

  def parse_void_coalescing():
    left = parse_ternary()
    if p.check(TokenDoubleQuestion):
      p.consume_current_and_newlines()
      right = parse_ternary()
      return VoidCoalescing(left, right)
    return left

  def parse_ternary():
    left = parse_or()
    mid = None
    right = None
    if p.check(TokenTernaryIf):
      p.consume_current_and_newlines()
      mid = parse_or()
      p.consume_newlines()
      if p.check(TokenTernaryElse):
        p.consume_current_and_newlines()
        right = parse_or()
    if mid is not None and right is not None:
      return IfThenElse(left, mid, right)
    if mid is None and right is None:
      return left
    raise LunaParserError(f'Incomplete ternary - both a truthy branch ">>" and a falsey branch "!>" must be provided')

  def parse_or():
    return parse_single_op_chain(p, parse_and, TokenOr, Some)
  
  def parse_and():
    return parse_single_op_chain(p, parse_equality, TokenAnd, All)
  
  def parse_equality():
    return parse_multi_op_chain(
      p,
      parse_addition,
      TOKEN_TO_EQUALITY_OP,
      EqualityChain
    )

  def parse_addition():
    return parse_multi_op_chain(
      p,
      parse_multiplication,
      TOKEN_TO_ADDITION_OP,
      AdditionChain
    )

  def parse_multiplication():
    return parse_multi_op_chain(
      p,
      parse_exponent,
      TOKEN_TO_MULTIPLICATION_OP,
      MultiplicationChain
    )

  def parse_exponent():
    return parse_single_op_chain(p, parse_inverse, TokenCaret, Exponent)

  def parse_inverse():
    if p.check(TokenMinus):
      p.consume()
      return Inverse(parse_inverse())
    return parse_invocation()

  def parse_invocation():
    term = parse_accessor_get()
    while p.check(TokenParenOpen):
      trace = Trace(
        p.current().trace.filename,
        p.current().trace.line_number,
        p.current().trace.col_number,
        term.path if isinstance(term, AccessorGet) else term
      )
      term = Invoke(term, parse_arguments(), trace)
    return term

  def parse_accessor_get():
    def parse_path_step():
      node = None
      if p.check(TokenParenOpen):
        p.consume_current_and_newlines()
        node = parse_expr()
        p.consume_newlines()
        if p.check(TokenParenClose):
          p.consume()
      else:
        node = parse_identifier()
      return node
    start_idx = p.idx
    nodes = [parse_value()]
    if p.check(TokenAccess):
      p.idx = start_idx # TODO: should probably not manipulate p.idx like this
      nodes[0] = parse_path_step()
      while p.check(TokenAccess):
        p.consume_current_and_newlines()
        nodes.append(parse_path_step())
      return AccessorGet(nodes)
    return nodes[0]
  
  def parse_value():
    t = p.current()
    match t:
      case TokenNumber() | TokenString():
        p.consume()
        return t.value
      case TokenName():
        return parse_name()
      case TokenAccessorSet():
        return parse_accessor_set()
      case TokenAccessorSetGlobal():
        return parse_accessor_set(True)
      case TokenFreeze():
        p.consume()
        return Frozen(parse_expr())
      case TokenBraceOpen():
        return parse_program()
      case TokenParenOpen():
        # this paren block is for "grouping", as opposed to parens for params/args.
        p.consume_current_and_newlines()
        node = parse_expr()
        p.consume_newlines()
        if p.check(TokenParenClose):
          p.consume()
          return node
        else:
          raise LunaParserError(f'Found unclosed ")": {node}')
      case TokenBracketOpen():
        return ListExpr(parse_comma_sep_seq(
          p,
          parse_expr,
          TokenBracketOpen,
          TokenBracketClose,
        ))
    raise LunaParserError(f'Unexpected value token: {t}')

  def parse_name():
    t = p.current()
    match t.value:
      case ReservedKeywords.TRUE:
        p.consume()
        return True
      case ReservedKeywords.FALSE:
        p.consume()
        return False
      case ReservedKeywords.VOID:
        p.consume()
        return luna_void
      case ReservedKeywords.CONTINUE:
        p.consume()
        return Continue()
      case ReservedKeywords.BREAK:
        p.consume()
        return Break()
      case ReservedKeywords.RETURN:
        p.consume()
        if not isinstance(p.current(), TokenParenOpen):
          return Return(False)
        return Return(parse_arguments(1, 1)[0])
      case ReservedKeywords.MAP:
        p.consume()
        return parse_map()
      case ReservedKeywords.IF:
        p.consume()
        condition = parse_arguments(1, 1)[0]
        if_branch = parse_program()
        else_branch = None
        if p.check(TokenName) and p.current().value == ReservedKeywords.ELSE:
          p.consume_current_and_newlines()
          else_branch = parse_program()
        return IfThenElse(condition, if_branch, else_branch)
      case ReservedKeywords.FUNCTION | ReservedKeywords.F:
        p.consume()
        return Function(parse_params(), parse_program())
      case ReservedKeywords.LOOP:
        p.consume()
        args = parse_arguments(1, 3)
        body = parse_program()
        loop_args = [args[0], None, None, body]
        # the loop iterator is an argument, but the loop item and idx are params.
        # args[x].varname is a hack to extract a string from AccessorGet without needing to write another parse_.
        # a custom parse_ should probably eventually be written to prevent the user
        # from passing in expressions that evaluate to strings.
        # TODO: write a custom parse block for loop constructs to avoid this bugged mess
        if len(args) >= 2 and isinstance(args[1], AccessorGet):
          loop_args[1] = args[1].path
        if len(args) == 3 and isinstance(args[2], AccessorGet):
          loop_args[2] = args[2].path
        return Loop(*loop_args)
      case ReservedKeywords.SWITCH:
        p.consume()
        condition = parse_arguments(1, 1)[0]
        return Switch(condition, parse_switch_body())
      case ReservedKeywords.FROM:
        p.consume()
        is_luna_standard_library_import = False
        if p.check(TokenString) and p.current().value != "":
          file_rel_path = p.current().value
          p.consume()
        elif p.check(TokenName):
          module_name = p.current().value
          if module_name not in LUNA_STANDARD_LIBRARY_FILENAMES:
            raise LunaParserError(f"Can\'t import unknown luna standard library module: {module_name}")
          file_rel_path = str(LUNA_STANDARD_LIBRARY_FILENAMES[module_name])
          is_luna_standard_library_import = True
          p.consume()
        else:
          raise LunaParserError("'from' must specify a valid path string leading to a .luna file such as 'a/b/filename', or a valid luna standard library module name such as luna (no quotes).")
        if p.check(TokenName) and p.current().value == ReservedKeywords.IMPORT:
          p.consume()
        else:
          raise LunaParserError("'from' must be followed by 'import'")
        # empty import is allowed to execute the file but not import anything
        if p.check(TokenName) and p.current().value == "void":
          p.consume()
          accessor_paths = []
        else:
          accessor_paths = parse_comma_sep_seq(
            p,
            parse_identifier,
            None,
            TokenNewline,
          )
        if on_import is not None and not is_luna_standard_library_import:
          # we trust that the luna standard library works
          on_import(file_rel_path)
        return Import(file_rel_path, accessor_paths)
      case _:
        # there is no p.consume() here because getting a single variable name has no special syntax
        return AccessorGet(parse_identifier())

  def parse_identifier():
    token = p.current()
    if p.check(TokenName):
      p.consume()
      return token.value
    raise LunaParserError(f'Expected identifer. Got: {token}')

  # END OF RECURSIVE DESCENT CHAIN

  def parse_map():
    def parse_map_kvp():
      key = parse_expr()
      if p.check(TokenColon):
        p.consume_current_and_newlines()
        return [key, parse_expr()]
      raise LunaParserError(f'Expected colon after map key. Got: {p.current()}')
    return MapExpr(parse_comma_sep_seq(
      p,
      parse_map_kvp,
      TokenBacktick,
      TokenBacktick,
    ))

  def parse_switch_body():
    def parse_switch_kvp():
      case = parse_expr()
      if isinstance(case, AccessorGet) and case.path == "_":
        # this is a good workaround to prevent "_" from being tokenized as a standalone token,
        # rather than as a valid start-of-name token
        case = SwitchCatchAllCase()
      if p.check(TokenColon):
        p.consume_current_and_newlines()
        branch = parse_expr()
        return (case, branch)
      raise LunaParserError(f'Expected colon after switch case. Got: {p.current()}')
    return parse_comma_sep_seq(
      p,
      parse_switch_kvp,
      TokenBacktick,
      TokenBacktick
    )

  def parse_accessor_set(is_global=False):
    p.consume()
    compound_assignment_token: Token|None = None
    if type(p.current()) in TOKEN_TO_ARITHMETIC_EXPR:
      compound_assignment_token = type(p.current())
      p.consume()
    # the accessor path is kind of the same thing as the get_accessor,
    # as get_accessor has no special syntax besides the path...
    get_accessor = parse_accessor_get()
    accessor_path = get_accessor.path
    value_expr = parse_expr()
    top_lvl_path_step = accessor_path if isinstance(accessor_path, str) else accessor_path[0]
    if isinstance(top_lvl_path_step, str):
      if top_lvl_path_step in RESERVED_KEYWORDS_SET:
        raise LunaParserError(f'Top-level variable name "{top_lvl_path_step}" cannot be a reserved keyword.')
      if not should_suppress_warnings:
        if top_lvl_path_step in BUILTIN_KEYWORDS_SET:
          print(f'[WARNING] Top-level variable name "{top_lvl_path_step}" shadows a built-in function of the same name.')
    if compound_assignment_token:
      value_expr = TOKEN_TO_ARITHMETIC_EXPR[compound_assignment_token](
        [get_accessor, value_expr]
      )
    return AccessorSet(get_accessor.path, value_expr, is_global)
      
  def parse_program():
    if p.check(TokenBraceOpen):
      p.consume_current_and_newlines()
    else:
      raise LunaParserError(f'Program must start with {"{"}. Got: {p.current()}')
    nodes = []
    while not p.check(TokenBraceClose):
      if p.check(TokenNewline):
        p.consume_current_and_newlines()
        continue
      nodes.append(parse_expr())
      if not p.check(TokenBraceClose) and not p.check(TokenNewline):
        raise LunaParserError(f'Invalid token found at end of Expr in Program: {p.current()}')
    p.consume()
    return Program(nodes)

  # "params" are () enclosed comma-separated sequences of identifiers.
  def parse_params() -> list[EvalExpr]:
    return parse_comma_sep_seq(
      p,
      parse_identifier,
      TokenParenOpen,
      TokenParenClose
    )

  # "arguments" are () enclosed comma-separated sequences of expressions.
  def parse_arguments(min_items: int = 0, max_items: int | None = None) -> list[EvalExpr]:
    return parse_comma_sep_seq(
      p,
      parse_expr,
      TokenParenOpen,
      TokenParenClose,
      min_items,
      max_items
    )

  return parse_file()
