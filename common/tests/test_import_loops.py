# test_import_loops.py

import pytest
from pathlib import Path
from ..find_import_loop import find_graph_cycle_from_node, get_import_paths, find_import_loop

def test_find_graph_cycle_from_node():
  no_cycle = [(1,2),(1,3),(1,4),(2,7),(3,7),(4,7),(7,9),(9,10),(1,7),(1,10)]
  assert find_graph_cycle_from_node(no_cycle, 1) == []
  cycle = [(1,2),(2,3),(3,1)]
  assert find_graph_cycle_from_node(cycle, 1) == [1,2,3,1]
  assert find_graph_cycle_from_node([(1,2)], 3) == []
  assert find_graph_cycle_from_node([], 3) == []
  assert find_graph_cycle_from_node([(1,1)], 1) == [1,1]
  cycle_not_including_node = [(1,10),(10,11),(11,12),(12,10)]
  assert find_graph_cycle_from_node(cycle_not_including_node, 1) == [10,11,12,10]
  cycle_not_reachable_from_node = [(1,2),(2,3),(10,11),(11,12),(12,10)]
  assert find_graph_cycle_from_node(cycle_not_reachable_from_node, 1) == []

def test_get_import_paths():
  assert get_import_paths("3") == []
  one_import = "3\nfrom 'a' import b\n3"
  assert get_import_paths(one_import) == ["a"]
  double_quotes = "3\nfrom \"a\" import b\n3"
  assert get_import_paths(double_quotes) == ["a"]
  one_import_multi_items = "3\nfrom 'a' import b, c, e\n3"
  assert get_import_paths(one_import_multi_items) == ["a"]
  three_imports = "3\nfrom 'a' import b\nfrom \"b\" import d\nfrom 'd' import f\n3"
  assert get_import_paths(three_imports) == ["a", "b", "d"]
  with pytest.raises(Exception):
    mismatched_quotes = "3\nfrom \"a' import b\n3"
    get_import_paths(mismatched_quotes)
  with pytest.raises(Exception):
    path_not_string = "3\nfrom a import b\n3"
    get_import_paths(path_not_string)

def test_find_import_loop():
  result_import_loop = find_import_loop(
    "import_test_dir/import_loop_a",
    Path(__file__).resolve().parent
  )
  assert result_import_loop == [
    'import_test_dir/import_loop_c.luna',
    'import_test_dir/import_loop_a.luna',
    'import_test_dir/import_loop_b.luna',
    'import_test_dir/import_loop_c.luna'
  ]

  result_no_import_loop = find_import_loop(
    "import_test_dir/import_no_loop_a",
    Path(__file__).resolve().parent
  )
  print(result_no_import_loop)
  assert result_no_import_loop == []
