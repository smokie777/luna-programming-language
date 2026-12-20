# luna_filesystem.py

from pathlib import Path
from common.error_handling import LunaFilesystemError
import luna_standard_library

LUNA_STANDARD_LIBRARY_DIR = Path(luna_standard_library.__file__).resolve().parent
LUNA_STANDARD_LIBRARY_FILENAMES: dict[str, Path] = {
  "luna": LUNA_STANDARD_LIBRARY_DIR / "luna",
}

# read the contents of a file.
# returns the file's contents as a string, and also its absolute path
def luna_readfile(rel_path: str, base_path: Path) -> tuple[str, Path]:
  rel_path += '.luna'
  try:
    target = (base_path / rel_path).resolve()
  except Exception:
    raise LunaFilesystemError(f'could not resolve relative file path for readfile: {rel_path}')
  try:
    return (target.read_text(encoding="utf-8"), target)
  except Exception:
    raise LunaFilesystemError(f'could not read file: {target}')
