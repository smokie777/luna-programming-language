# test_import_loops.py

from pathlib import Path
from ..find_import_loop import get_import_paths, find_import_loop
from ..luna_filesystem import get_abs_path

base_path = Path(__file__).resolve().parent

def test_get_import_paths():
  no_imports = "3"
  assert get_import_paths(no_imports) == []
  one_import = "3\nfrom 'a' import b\n3"
  assert get_import_paths(one_import) == ["a"]
  one_import_multi_items = "3\nfrom 'a' import b, c, e\n3"
  assert get_import_paths(one_import_multi_items) == ["a"]
  three_imports = "3\nfrom 'a' import b\nfrom \"b\" import d\nfrom 'd' import f\n3"
  assert get_import_paths(three_imports) == ["a", "b", "d"]

def test_find_import_loop():
  result_import_loop = find_import_loop(
    get_abs_path("import_test_dir/import_loop_a", base_path),
    base_path
  )
  assert result_import_loop == [
    'import_test_dir/import_loop_a.luna',
    'import_test_dir/import_loop_b.luna',
    'import_test_dir/import_loop_c.luna'
  ]

  result_no_import_loop = find_import_loop(
    get_abs_path("import_test_dir/import_no_loop_a", base_path),
    base_path
  )
  assert result_no_import_loop == []
