"""Check that the code shown in the tutorial READMEs matches the source code.

Every java, xml, yaml, json and properties code block in a tutorial README.md must be the
content (or an excerpt) of a file in the same tutorial folder. Indentation is ignored, so an
excerpt may be un-indented. Put <!-- readme-check: skip --> on the line before a block that
is an illustration rather than a copy of the code.

Usage: python .github/scripts/check_readme_code.py [repository root]
"""

import pathlib
import re
import sys

CHECKED_LANGUAGES = {"java", "xml", "yaml", "json", "properties"}
SOURCE_SUFFIXES = {".java", ".xml", ".yml", ".yaml", ".json", ".avsc", ".properties"}
SKIP_MARKER = "<!-- readme-check: skip -->"
BLOCK = re.compile(r"^```(\w+)\n(.*?)^```", re.MULTILINE | re.DOTALL)


def lines(text):
    """Lines without indentation, trailing whitespace and blank lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def contains(source, block):
    size = len(block)
    return any(source[i:i + size] == block for i in range(len(source) - size + 1))


def check_tutorial(folder):
    sources = [
        lines(path.read_text(encoding="utf-8"))
        for path in folder.rglob("*")
        if path.is_file() and path.suffix in SOURCE_SUFFIXES and "target" not in path.parts
    ]
    readme = (folder / "README.md").read_text(encoding="utf-8")
    problems = []
    for match in BLOCK.finditer(readme):
        language, code = match.group(1), match.group(2)
        if language not in CHECKED_LANGUAGES:
            continue
        line_number = readme.count("\n", 0, match.start()) + 1
        if readme[:match.start()].rstrip().endswith(SKIP_MARKER):
            continue
        block = lines(code)
        if block and not any(contains(source, block) for source in sources):
            problems.append(f"{folder.name}/README.md:{line_number}: {language} block "
                            f"starting with '{block[0]}' does not match any file in {folder.name}/")
    return problems


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    tutorials = sorted(p.parent for p in root.glob("*/README.md") if (p.parent / "pom.xml").exists())
    problems = [problem for folder in tutorials for problem in check_tutorial(folder)]
    for problem in problems:
        print(problem)
    print(f"Checked {len(tutorials)} tutorials: {len(problems)} code block(s) out of sync.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
