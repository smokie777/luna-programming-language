# luna_filesystem.py

from pathlib import Path
from common.error_handling import LunaFilesystemError

BASE_PATH = Path(__file__).resolve().parent

def luna_readfile(rel_path: str, base_path: Path = BASE_PATH) -> str:
  try:
    target = (base / rel_path).resolve()
  except Exception:
    raise LunaFilesystemError(f'could not resolve file path for readfile: {target}')
  try:
    return target.read_text(encoding="utf-8")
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