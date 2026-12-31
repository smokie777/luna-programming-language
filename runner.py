# runner.py

import time
import sys
from tokenizer.luna_tokenize import luna_tokenize
from parser.luna_parse import luna_parse
from interpreter.luna_eval import luna_eval
from interpreter.Env import Env
from common.error_handling import LunaError
from common.luna_print import red
from pathlib import Path
from common.find_import_loop import find_import_loop
from common.luna_filesystem import luna_readfile

# tokenizes, parses, and interprets a string of luna code.
def run_luna_code(
  abs_path: Path,
  should_show_time: bool = False,
  should_suppress_warnings: bool = False,
  should_show_tokens: bool = False,
  should_show_ast: bool = False,
):
  base_path = abs_path.parent

  start_time = time.perf_counter() if should_show_time else 0

  try:
    import_loop = find_import_loop(abs_path, base_path)
    if import_loop:
      print(f'Import loop detected! Unable to run file: "{abs_path.name}"\nthe file: {"\nimports file: ".join([f'"{i}"' for i in [*import_loop, import_loop[0]]])}')
      sys.exit(1)

    source = luna_readfile(abs_path)

    tokens = luna_tokenize(source, abs_path.stem)
    if should_show_tokens:
      print(*tokens, sep=", ")

    ast = luna_parse(tokens, should_suppress_warnings)
    if should_show_ast:
      print(*ast, sep=", ")

    luna_eval(ast, Env(None, base_path))

  except LunaError as e:
    print(red(f'[{type(e).__name__}] {e}'))
    print('Stack trace (most recent call last):')
    for i in e.stacktrace[::-1]:
      print(i)

  if should_show_time:
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    print(f"Execution time: {elapsed_time:.6f} seconds")
