# runner.py

import time
import sys
from tokenizer.luna_tokenize import luna_tokenize
from parser.luna_parse import luna_parse
from interpreter.luna_eval import luna_eval
from interpreter.Env import Env
from interpreter.create_default_env import create_default_env
from common.error_handling import LunaRuntimeError, LunaTestError, LunaInterpreterError, LunaParserError, LunaTokenizerError, LunaFilesystemError
from common.luna_print import print_red
from pathlib import Path
from common.find_import_loop import find_import_loop

# tokenizes, parses, and interprets a string of luna code.
def run_luna_code(
  luna_code: str,
  env: Env | None = None,
  root_rel_path: Path | None = None,
  root_base_path: Path | None = None,
  should_show_time: bool = False,
  should_suppress_warnings: bool = False,
  should_show_tokens: bool = False,
  should_show_ast: bool = False,
):
  if env is None:
    env = create_default_env(root_base_path)
  
  start_time = time.perf_counter() if should_show_time else 0

  try:
    import_loop = find_import_loop(root_rel_path.stem, root_base_path)
    if import_loop:
      print(f'Import loop detected! Unable to run file: "{root_rel_path.relative_to(root_base_path).as_posix()}"\nfile: {"\nimports file: ".join([f'"{i}"' for i in import_loop])}')
      sys.exit(1)

    tokens = luna_tokenize(luna_code)
    if should_show_tokens:
      print(tokens)

    ast = luna_parse(tokens, should_suppress_warnings)
    if should_show_ast:
      print(ast)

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

  if should_show_time:
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    print(f"Execution time: {elapsed_time:.6f} seconds")
