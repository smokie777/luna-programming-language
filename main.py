# main.py

import sys
from runner import run_luna_code
from pathlib import Path
from commmon.find_import_loop import find_import_loop

# main() is the main entry point to running luna code.
# when the user runs "luna filename.luna", main() executes.
def main():
  should_show_time = "-t" in sys.argv
  should_suppress_warnings = "-w" in sys.argv
  should_show_tokens = "-o" in sys.argv
  should_show_ast = "-a" in sys.argv

  args = [arg for arg in sys.argv[1:] if arg not in ("-t", "-w", "-a", "-o")]

  if len(args) != 1:
    print(
"""
Usage: python main.py [-t] [-s] <filename>
[-t]: print execution time
[-w]: suppress warnings
[-o]: print tokens
[-a]: print AST
""")
    sys.exit(1)

  with open(args[0], "r", encoding="utf-8") as file:
    source = file.read()

  import_loop = find_import_loop(args[0])

  if import_loop:
    print(f'Unable to run {args[0]}, import loop detected: {import_loop}')

  run_luna_code(
    source,
    None,
    Path(args[0]).resolve().parent,
    True,
    should_show_time,
    should_suppress_warnings,
    should_show_tokens,
    should_show_ast
  )


if __name__ == "__main__":
  main()
