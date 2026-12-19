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

# def write_relative(rel_path: str | Path, content: str, base: Path = BASE_DIR) -> Path:
#     target = (base / rel_path).resolve()
#     target.parent.mkdir(parents=True, exist_ok=True)  # create missing parent folders
#     target.write_text(content, encoding="utf-8")
#     return target


# # Current file's directory
# print(read_relative("test.luna"))
# write_relative("output/2026/result.txt", "Hello\n")