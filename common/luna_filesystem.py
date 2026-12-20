# luna_filesystem.py

from pathlib import Path
from common.error_handling import LunaFilesystemError
import luna_standard_library

LUNA_STANDARD_LIBRARY_DIR = Path(luna_standard_library.__file__).resolve().parent
LUNA_STANDARD_LIBRARY_FILENAMES: dict[str, Path] = {
  "luna": LUNA_STANDARD_LIBRARY_DIR / "luna",
}

# takes a relative path such as "a"
# and a base path such as C:\projects
# and returns an abs path such as C:\projects\a.luna
def get_abs_path(rel_path: str, base_path: Path) -> Path:
  rel_path += '.luna'
  try:
    return (base_path / rel_path).resolve()
  except Exception:
    raise LunaFilesystemError(f'could not resolve relative path {rel_path} and base path {base_path} into an absolute path.')

# get the text contents of a file by abs path
def luna_readfile(abs_path: Path) -> str:
  try:
    return abs_path.read_text(encoding="utf-8")
  except Exception:
    raise LunaFilesystemError(f'could not read file at absolute path: {abs_path}')
