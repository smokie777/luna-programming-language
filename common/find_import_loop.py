# find_import_loop.py

from tokenizer.Token import VALID_WHITESPACE_CHARS
from pathlib import Path
from common.luna_filesystem import luna_readfile, LunaFilesystemError
from enum import Enum

# get a list of all relative import paths
# from a given string of luna code.
# this algorithm is implemented as a small state machine.
# it accepts any string as a valid import path for the sake
# of detecting import loops.
# proper path validation is handled during luna_parse.
def get_import_paths(s: str) -> list[str]:
  class State(Enum):
    DEFAULT = "DEFAULT"
    IN_IMPORT_PATH = "IN_IMPORT_PATH"
    IN_IMPORT_PATH_STRING = "IN_IMPORT_PATH_STRING"

  s += " "
  import_paths: list[str] = []
  seq = ""
  import_path_string_quote_type = None
  state = State.DEFAULT

  i = 0

  while i < len(s):
    c = s[i]

    if state == State.IN_IMPORT_PATH:
      # in an import path, look only for the start of a string
      if seq == "" and c == " ":
        pass
      elif c == "'" or c == '"':
        state = state.IN_IMPORT_PATH_STRING
        import_path_string_quote_type = c
      else:
        raise LunaFilesystemError(f'Import path must be a string. Got unexpected character at start of string: {c}')
    elif state == State.IN_IMPORT_PATH_STRING:
      # in an import path, capture all characters
      if c == import_path_string_quote_type:
        if seq == "":
          raise LunaFilesystemError('Import path cannot be empty.')
        import_paths.append(seq)
        seq = ""
        import_path_string_quote_type = None
        state = state.DEFAULT
      else:
        seq += c
    elif state == State.DEFAULT:
      # in default state, look only for an import
      if c in VALID_WHITESPACE_CHARS:
        seq = ""
      else:
        seq += c
        if seq == "from":
          state = State.IN_IMPORT_PATH
          seq = ""

    i += 1
  
  if state != State.DEFAULT:
    raise LunaFilesystemError(f'Invalid import sequence found at end of file: {seq}')

  return import_paths

# return any cycle in graph where the traversal begins at node.
# the cycle must be reachable from node, but may or may not include node.
# the graph is represented as a list of directional edges.
# graph nodes must be strings.
# returns a list of nodes describing the cycle.
# returns [] if there is no cycle.
def find_graph_cycle_from_node(edges: list[tuple[str, str]], node: str) -> list[str]:
  if not edges:
    return []

  adj_list: dict[str, set[str]] = {}

  for start, end in edges:
    if start not in adj_list:
      adj_list[start] = set()
    if end not in adj_list:
      adj_list[end] = set()
    adj_list[start].add(end)

  if node not in adj_list:
    return []

  paths: list[list[str]] = [[node]]
  while True:
    new_paths: list[list[str]] = []
    for path in paths:
      for next_node in adj_list[path[-1]]:
        if next_node in path:
          ret = [*path, next_node]
          return ret[ret.index(next_node):]
        new_paths.append([*path, next_node])
    if new_paths:
      paths = new_paths
    else:
      return []

# return any import loop in a luna file as a list of relative path strings.
# returns [] if there is no import loop.
# an import loop is defined as a loop in file imports.
# import values are not considered.
def find_import_loop(root_rel_path: str, root_base_path: Path) -> list[str]:
  # a file's import structure can be described as a graph
  # where each node is a file abs path.
  # graph edges are directional and describe import direction.
  # an import loop is thus a cycle in this graph.
  edges: list[tuple[str, str]] = []

  nodes: list[tuple[str, Path]] = [(root_rel_path, root_base_path)]
  while nodes:
    rel_path, base_path = nodes.pop()
    source, abs_path = luna_readfile(rel_path, base_path)
    import_rel_paths = get_import_paths(source)
    new_nodes = []
    for p_rel_path in import_rel_paths:
      p_abs_path = (abs_path.parent / (p_rel_path + ".luna")).resolve()
      edges.append((str(abs_path), str(p_abs_path)))
      cycle = find_graph_cycle_from_node(edges, str(abs_path))
      if cycle:
        return [
          Path(p).relative_to(root_base_path).as_posix()
          for p in cycle
        ]
      new_nodes.append((p_rel_path, abs_path.parent))
    nodes.extend(new_nodes)
  
  return []
