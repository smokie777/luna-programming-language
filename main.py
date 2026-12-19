# main.py

import sys
from pathlib import Path
from runner import run_luna_code
from common.find_import_loop import find_import_loop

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

  root_rel_path = Path(args[0]).resolve()
  root_base_path = root_rel_path.parent

  with open(root_rel_path, "r", encoding="utf-8") as file:
    source = file.read()

  import_loop = find_import_loop(root_rel_path.stem, root_base_path)

  if import_loop:
    print(f'Import loop detected! Unable to run file: "{root_rel_path.relative_to(root_base_path).as_posix()}"\nfile: {"\nimports file: ".join([f'"{i}"' for i in import_loop])}')
    sys.exit(1)

  run_luna_code(
    source,
    None,
    root_base_path,
    True,
    should_show_time,
    should_suppress_warnings,
    should_show_tokens,
    should_show_ast
  )


if __name__ == "__main__":
  main()
