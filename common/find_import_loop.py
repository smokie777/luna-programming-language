# find_import_loop.py

from pathlib import Path
from common.luna_filesystem import luna_readfile, get_abs_path
from tokenizer.luna_tokenize import luna_tokenize
from parser.luna_parse import luna_parse

# get a list of all relative import paths
# from a given string of luna code.
def get_import_paths(s: str) -> list[str]:
  paths: list[str] = []
  luna_parse(
    luna_tokenize(s),
    should_suppress_warnings=True,
    on_import=paths.append
  )
  return paths

# return any import loop in a luna file as a list of path strings
# where the last item in list imports the first item in list.
# returns [] if there is no import loop.
# an import loop is defined as a loop in import file paths.
# imported variables are not considered.
def find_import_loop(root_abs_path: Path, root_base_path: Path) -> list[str]:
  import_seq = [root_abs_path]
  visited = set([root_abs_path]) # Path is hashable

  def dfs(abs_path: Path):
    nonlocal import_seq
    nonlocal visited
    source = luna_readfile(abs_path)
    import_rel_paths = get_import_paths(source)
    for import_rel_path in import_rel_paths:
      import_base_path = abs_path.parent
      import_abs_path = get_abs_path(import_rel_path, import_base_path)
      if import_abs_path in visited:
        cycle = import_seq[import_seq.index(import_abs_path):]
        return [p.relative_to(root_base_path, walk_up=True).as_posix() for p in cycle]
      import_seq.append(import_abs_path)
      visited.add(import_abs_path)
      maybe_cycle = dfs(import_abs_path)
      if maybe_cycle:
        return maybe_cycle
      import_seq.pop()
      visited.remove(import_abs_path)
    return []

  return dfs(root_abs_path)
