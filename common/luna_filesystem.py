# luna_filesystem.py

from pathlib import Path
from common.error_handling import LunaFilesystemError
import luna_standard_library
from interpreter.LunaVoid import LunaVoid, luna_void

LUNA_STANDARD_LIBRARY_DIR = Path(luna_standard_library.__file__).resolve().parent
LUNA_STANDARD_LIBRARY_FILENAMES: dict[str, Path] = {
  "luna": LUNA_STANDARD_LIBRARY_DIR / "luna",
}

# takes a relative path such as "a"
# and a base path such as C:\projects
# and returns an abs path such as C:\projects\a.luna
def get_abs_path(
  rel_path: str,
  base_path: Path,
  should_add_luna_extension: bool = True
) -> Path:
  if should_add_luna_extension:
    rel_path += '.luna'
  try:
    return (base_path / rel_path).resolve()
  except Exception:
    raise LunaFilesystemError(f'could not resolve relative path {rel_path} and base path {base_path} into an absolute path.')

# get the text contents of a file
def luna_readfile(abs_path: Path) -> str:
  try:
    return abs_path.read_text(encoding="utf-8")
  except Exception:
    raise LunaFilesystemError(f'could not read file at absolute path: {abs_path}')

# write text contents to a file
def luna_writefile(abs_path: Path, text: str) -> LunaVoid:
  try:
    abs_path.write_text(text, encoding="utf-8")
    return luna_void
  except Exception:
    raise LunaFilesystemError(f'could not write to file at absolute path: {abs_path}')
  