# main.py

import sys
from importlib.resources import files

from tokenizer.luna_tokenize import luna_tokenize
from parser.luna_parse import luna_parse
from interpreter.luna_eval import luna_eval
from interpreter.create_default_env import create_default_env
from common.error_handling import LunaRuntimeError, LunaTestError, LunaInterpreterError, LunaParserError, LunaTokenizerError, LunaFilesystemError
from common.luna_print import print_red
from interpreter.LunaMap import LunaMap
from interpreter.expressions import EvalExpr
from interpreter.Env import Env
import time

# hardcoded to avoid a filesystem lookup during luna file execution
LIB_FILENAMES = [
  'data_structures.luna'
]

def luna_eval_with_error_handling(ast: EvalExpr, env: Env):
  try:
    luna_eval(ast, env)
  except LunaRuntimeError as e:
    print_red(f'[LUNA RUNTIME ERROR 😂] {e}')
  except LunaTestError as e:
    print_red(f'[LUNA TEST ERROR 😂] {e}')
  except LunaInterpreterError as e:
    print_red(f'[LUNA INTERPRETER ERROR 😂] {e}')
  except LunaParserError as e:
    print_red(f'[LUNA PARSER ERROR 😂] {e}')
  except LunaTokenizerError as e:
    print_red(f'[LUNA TOKENIZER ERROR 😂] {e}')
  except LunaFilesystemError as e:
    print_red(f'[LUNA FILESYSTEM ERROR 😂] {e}')

def main(luna_file_contents: str = None, env: Env = None):
  should_show_time = "-t" in sys.argv
  should_suppress_warnings = "-s" in sys.argv
  should_show_tokens = "-o" in sys.argv
  should_show_ast = "-a" in sys.argv

  args = [arg for arg in sys.argv[1:] if arg not in ("-t", "-s", "-a", "-o")]

  if len(args) != 1:
    print(
"""
Usage: python main.py [-t] [-s] <filename>
[-t]: print execution time
[-s]: suppress warnings
[-o]: print tokens
[-a]: print AST
""")
    sys.exit(1)

  if env is None:
    env = create_default_env()
  env.state.set('luna', LunaMap()) # standard library functions go here

  for filename in LIB_FILENAMES:
    source = files("lib").joinpath(filename).read_text(encoding="utf-8")
    tokens = luna_tokenize(source)
    ast = luna_parse(tokens, True)
    luna_eval_with_error_handling(ast, env)

  if luna_file_contents is None:
    with open(args[0], "r", encoding="utf-8") as file:
      luna_file_contents = file.read()
  
  start_time = time.perf_counter() if should_show_time else 0
  
  tokens = luna_tokenize(luna_file_contents)
  if should_show_tokens:
    print(tokens)
  ast = luna_parse(tokens, should_suppress_warnings)
  if should_show_ast:
    print(ast)
  luna_eval_with_error_handling(ast, env)

  if should_show_time:
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    print(f"Execution time: {elapsed_time:.6f} seconds")


if __name__ == "__main__":
  main()
