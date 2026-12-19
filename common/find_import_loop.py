# find_import_loop.py

from pathlib import Path
from common.luna_filesystem import luna_readfile, LUNA_STANDARD_LIBRARY_DIR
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
      # exclude luna standard library files from import loop detection
      if p_abs_path.is_relative_to(LUNA_STANDARD_LIBRARY_DIR):
        continue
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
