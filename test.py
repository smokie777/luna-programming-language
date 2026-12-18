from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent  # directory containing this script


def read_relative(rel_path: str | Path, base: Path = BASE_DIR) -> str:
    target = (base / rel_path).resolve()
    print('target=', target)
    print(type(target))
    print('base=', base)
    print(type(BASE_DIR))
    return target.read_text(encoding="utf-8")

def write_relative(rel_path: str | Path, content: str, base: Path = BASE_DIR) -> Path:
    target = (base / rel_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)  # create missing parent folders
    target.write_text(content, encoding="utf-8")
    return target


# Current file's directory
print(read_relative("test.luna"))
write_relative("output/2026/result.txt", "Hello\n")
# Current file's directory
read_relative("notes.txt")

# Subdirectories
read_relative("data/2026/report.txt")

# Parent or sibling folders
read_relative("../shared/config.json")
read_relative("../../other_project/inputs/data.csv")