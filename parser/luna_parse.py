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
  if len(tokens) == 0:
    return Program([])

  idx = 0

  # Check whether the current token belongs to the given class.
  def check(token_class: type[Token]) -> bool:
    return idx < len(tokens) and isinstance(tokens[idx], token_class)

  # get the current token
  def current() -> Token:
    if idx >= len(tokens):
      raise LunaParserError(f'Unexpected end of file')
    return tokens[idx]

  # consume the current token
  def consume():
    nonlocal idx
    if idx >= len(tokens):
      raise LunaParserError(f'Unexpected end of file')
    idx += 1

  # consume all newlines starting at the current token
  def consume_newlines():
    nonlocal idx
    while check(TokenNewline):
      consume()

  # consume the current token, and all newlines after it
  def consume_current_and_newlines():
    consume()
    consume_newlines()

  # parse_file is the entry point into the parsing of a file.
  def parse_file() -> Program:
    nonlocal idx
    nodes = []
    while True:
      consume_newlines()
      if idx >= len(tokens): # check for EOF
        break
      nodes.append(parse_expr())
      if check(TokenNewline):
        continue
      raise LunaParserError(f'Unexpected token at end of expression in File: {current()}')
    return Program(nodes)

  # parse_expr initiates descent into the operator precedence chain.
  def parse_expr():
    return parse_ternary()

  def parse_ternary():
    nonlocal idx
    left = parse_or()
    mid = None
    right = None
    if check(TokenTernaryIf):
      consume_current_and_newlines()
      mid = parse_or()
      consume_newlines()
      if check(TokenTernaryElse):
        consume_current_and_newlines()
        right = parse_or()
    if mid is not None and right is not None:
      return IfThenElse(left, mid, right)
    if mid is None and right is None:
      return left
    raise LunaParserError(f'Incomplete ternary - both a truthy case >> and a falsey case !> must be provided')

  def _parse_single_op_chain(
    next_parse_fn: Callable,
    op_token_class: type[Token],
    ast_node_constructor: type[Some | All | Exponent]
  ):
    nonlocal idx
    nodes = [next_parse_fn()]
    while check(op_token_class):
      consume_current_and_newlines()
      nodes.append(next_parse_fn())
    return nodes[0] if len(nodes) == 1 else ast_node_constructor(nodes)

  def _parse_multi_op_chain(
    next_parse_fn: Callable,
    op_token_type_map: dict,
    ast_node_constructor: type[EqualityChain | AdditionChain | MultiplicationChain]
  ):
    nonlocal idx
    items = [next_parse_fn()]
    operators = []
    while idx < len(tokens) and type(tokens[idx]) in op_token_type_map:
      operators.append(op_token_type_map[type(tokens[idx])])
      consume_current_and_newlines()
      items.append(next_parse_fn())
    return items[0] if len(items) == 1 else ast_node_constructor(items, operators)

  def parse_or():
    return _parse_single_op_chain(parse_and, TokenOr, Some)
  
  def parse_and():
    return _parse_single_op_chain(parse_equality, TokenAnd, All)
  
  def parse_equality():
    return _parse_multi_op_chain(
      parse_addition,
      TOKEN_TO_EQUALITY_OP,
      EqualityChain
    )

  def parse_addition():
    return _parse_multi_op_chain(
      parse_multiplication,
      TOKEN_TO_ADDITION_OP,
      AdditionChain
    )

  def parse_multiplication():
    return _parse_multi_op_chain(
      parse_exponent,
      TOKEN_TO_MULTIPLICATION_OP,
      MultiplicationChain
    )

  def parse_exponent():
    return _parse_single_op_chain(parse_inverse, TokenCaret, Exponent)

  def parse_inverse():
    nonlocal idx
    if check(TokenMinus):
      consume()
      return Inverse(parse_inverse())
    return parse_invocation()

  def parse_invocation():
    nonlocal idx
    term = parse_accessor_get()
    while check(TokenParenOpen):
      term = Invoke(term, parse_arguments("invoke"))
    return term

  def _parse_accessor_path_step():
    nonlocal idx
    node = None
    if check(TokenParenOpen):
      consume_current_and_newlines()
      node = parse_expr()
      consume_newlines()
      if check(TokenParenClose):
        consume()
    else:
      node = parse_identifier()
    return node

  def parse_accessor_get():
    nonlocal idx
    start_idx = idx
    nodes = [parse_value()]
    if check(TokenAccess):
      idx = start_idx
      nodes[0] = _parse_accessor_path_step()
      while check(TokenAccess):
        consume_current_and_newlines()
        nodes.append(_parse_accessor_path_step())
      return AccessorGet(nodes)
    return nodes[0]
  
  def parse_value():
    nonlocal idx
    t = current()
    match t:
      case TokenNumber() | TokenString():
        consume()
        return t.value
      case TokenName():
        return parse_name()
      case TokenAccessorSet():
        return parse_accessor_set()
      case TokenAccessorSetGlobal():
        return parse_accessor_set(True)
      case TokenFreeze():
        consume()
        return Frozen(parse_expr())
      case TokenBraceOpen():
        return parse_program()
      case TokenParenOpen():
        # this paren block is for "grouping", as opposed to parens for params/args.
        consume_current_and_newlines()
        node = parse_expr()
        consume_newlines()
        if check(TokenParenClose):
          consume()
          return node
        else:
          raise LunaParserError(f'Found unclosed ")": {node}')
      case TokenBracketOpen():
        return parse_list()
    raise LunaParserError(f'Unexpected value token: {t}')

  def parse_name():
    nonlocal idx
    t = current()
    match t.value:
      case ReservedKeywords.TRUE:
        consume()
        return True
      case ReservedKeywords.FALSE:
        consume()
        return False
      case ReservedKeywords.VOID:
        consume()
        return luna_void
      case ReservedKeywords.CONTINUE:
        consume()
        return Continue()
      case ReservedKeywords.BREAK:
        consume()
        return Break()
      case ReservedKeywords.RETURN:
        consume()
        if not isinstance(current(), TokenParenOpen):
          return Return(False)
        return Return(parse_arguments(t.value, [1])[0])
      case ReservedKeywords.MAP:
        consume()
        return MapExpr(parse_map_body())
      case ReservedKeywords.IF:
        consume()
        condition = parse_arguments(t.value, [1])[0]
        if_branch = parse_program()
        else_branch = None
        if check(TokenName) and current().value == ReservedKeywords.ELSE:
          consume_current_and_newlines()
          else_branch = parse_program()
        return IfThenElse(condition, if_branch, else_branch)
      case ReservedKeywords.FUNCTION | ReservedKeywords.F:
        consume()
        return Function(parse_params(t.value), parse_program())
      case ReservedKeywords.LOOP:
        consume()
        args = parse_arguments(t.value, [1, 2, 3])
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
        consume()
        condition = parse_arguments(t.value, [1])[0]
        cases, branches = parse_switch_body()
        return Switch(condition, cases, branches)
      case ReservedKeywords.FROM:
        consume()
        is_luna_standard_library_import = False
        if check(TokenString) and current().value != "":
          file_rel_path = current().value
          consume()
        elif check(TokenName):
          module_name = current().value
          if module_name not in LUNA_STANDARD_LIBRARY_FILENAMES:
            raise LunaParserError(f"Can\'t import unknown luna standard library module: {module_name}")
          file_rel_path = str(LUNA_STANDARD_LIBRARY_FILENAMES[module_name])
          is_luna_standard_library_import = True
          consume()
        else:
          raise LunaParserError("'from' must specify a valid path string leading to a .luna file such as 'a/b/filename', or a valid luna standard library module name such as luna (no quotes).")
        if check(TokenName) and current().value == ReservedKeywords.IMPORT:
          consume()
        else:
          raise LunaParserError("'from' must be followed by 'import'")
        accessor_paths = []
        # empty import is allowed to execute the file but not import anything
        if check(TokenName) and current().value == "void":
          consume()
        else:
          while True:
            accessor_paths.append(parse_identifier())
            if check(TokenComma):
              consume()
              continue
            elif check(TokenNewline):
              break
            else:
              raise LunaParserError("'import' values must be separated by commas")
        if on_import is not None and not is_luna_standard_library_import:
          # we trust that the luna standard library works
          on_import(file_rel_path)
        return Import(file_rel_path, accessor_paths)
      case _:
        # there is no consume() here because getting a single variable name has no special syntax
        return AccessorGet(parse_identifier())

  def parse_identifier():
    token = current()
    if check(TokenName):
      consume()
      return token.value
    raise LunaParserError(f'Expected identifer. Got: {token}')

  def parse_params(construct_name: str):
    nonlocal idx
    if check(TokenParenOpen):
      consume_current_and_newlines()
      if check(TokenParenClose):
        consume()
        return []
    else:
      raise LunaParserError(f'Params for "{construct_name}" must be enclosed in ().')
    params = [parse_identifier()]
    consume_newlines()
    while check(TokenComma):
      consume_current_and_newlines()
      params.append(parse_identifier())
      consume_newlines()
    if check(TokenParenClose):
      consume()
      return params
    raise LunaParserError(f'Params for "{construct_name}" must be enclosed in ().')

  def parse_arguments(
    construct_name: str,
    exact_num_args: list|None = None
  ):
    nonlocal idx
    if check(TokenParenOpen):
      consume_current_and_newlines()
      if check(TokenParenClose):
        consume()
        if not exact_num_args:
          return []
        raise LunaParserError(f'"{construct_name}" must have {exact_num_args} args, got: 0')
    else:
      raise LunaParserError(f'Arguments for "{construct_name}" must be enclosed in ().')
    args = [parse_expr()]
    consume_newlines()
    while check(TokenComma):
      consume_current_and_newlines()
      args.append(parse_expr())
      consume_newlines()
    if check(TokenParenClose):
      consume()
      if exact_num_args is None or len(args) in exact_num_args:
        return args
      raise LunaParserError(f'"{construct_name}" must have {exact_num_args} args, got: {len(args)}')
    raise LunaParserError(f'Arguments for "{construct_name}" must be enclosed in ().')

  def parse_map_body():
    nonlocal idx
    if check(TokenBacktick):
      consume_current_and_newlines()
      if check(TokenBacktick):
        consume()
        return []
    else:
      raise LunaParserError(f'map body must start with backtick. Got: {current()}')
    aa = []
    while True:
      key = parse_expr()
      consume_newlines()
      if check(TokenColon):
        consume_current_and_newlines()
        aa.append([key, parse_expr()])
        consume_newlines()
        if check(TokenComma):
          consume_current_and_newlines()
          continue
        if check(TokenBacktick):
          consume()
          return aa
        raise LunaParserError(f'Expected comma or backtick after map value. Got: {current()}')
      raise LunaParserError(f'Expected colon after map key. Got: {current()}')

  def parse_switch_body():
    nonlocal idx
    if check(TokenBacktick):
      consume_current_and_newlines()
      if check(TokenBacktick):
        consume()
        return [], []
    else:
      raise LunaParserError(f'Switch body must start with backtick. Got: {current()}')
    cases = []
    branches = []
    while True:
      case = parse_expr()
      if isinstance(case, AccessorGet) and case.path == "_":
        # this is a good workaround to prevent "_" from being tokenized as a standalone token,
        # rather than as a valid start-of-name token
        case = SwitchCatchAllCase()
      cases.append(case)
      consume_newlines()
      if check(TokenColon):
        consume_current_and_newlines()
        branches.append(parse_expr())
        consume_newlines()
        if check(TokenComma):
          consume_current_and_newlines()
          continue
        if check(TokenBacktick):
          consume()
          return cases, branches
        raise LunaParserError(f'Expected comma or backtick after switch branch. Got: {current()}')
      raise LunaParserError(f'Expected colon after switch case. Got: {current()}')

  def parse_accessor_set(is_global=False):
    nonlocal idx
    consume()
    compound_assignment_token: Token|None = None
    if type(current()) in TOKEN_TO_ARITHMETIC_EXPR:
      compound_assignment_token = type(current())
      consume()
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
    nonlocal idx
    if check(TokenBraceOpen):
      consume_current_and_newlines()
    else:
      raise LunaParserError(f'Program must start with {"{"}. Got: {current()}')
    nodes = []
    while not check(TokenBraceClose):
      if check(TokenNewline):
        consume_current_and_newlines()
        continue
      nodes.append(parse_expr())
      if not check(TokenBraceClose) and not check(TokenNewline):
        raise LunaParserError(f'Invalid token found at end of Expr in Program: {current()}')

    consume()
    return Program(nodes)

  def parse_list():
    nonlocal idx
    if check(TokenBracketOpen):
      consume_current_and_newlines()
      if check(TokenBracketClose):
        consume()
        return ListExpr([])
    else:
      raise LunaParserError(f'List must start with [. Got: {current()}')
    nodes = [parse_expr()]
    consume_newlines()
    while check(TokenComma):
      consume_current_and_newlines()
      nodes.append(parse_expr())
      consume_newlines()
    if check(TokenBracketClose):
      consume()
      return ListExpr(nodes)
    raise LunaParserError(f'List must end with ]. Got: {current()}')

  return parse_file()
