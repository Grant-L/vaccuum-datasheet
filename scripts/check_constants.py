"""Constants gate.

Physical constants are typed once, in constants.py. This scan fails if a
numeric literal elsewhere in the code matches one of them, or if
scipy.constants is imported. Run from the repository root.
"""

import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import constants  # noqa: E402

GUARDED = {
    name: float(getattr(constants, name))
    for name in dir(constants)
    if name.isupper() and isinstance(getattr(constants, name), (int, float))
}


def matches(value):
    for name, ref in GUARDED.items():
        if ref and abs(value - ref) <= 2e-4 * abs(ref):
            return name
    return None


def scan():
    problems = []
    files = sorted(list((ROOT / "scripts").glob("*.py")) + list((ROOT / "laws").glob("*.py")))
    for path in files:
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                name = matches(node.value)
                if name:
                    problems.append("%s:%d literal %r duplicates %s" % (path.relative_to(ROOT), node.lineno, node.value, name))
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                module = getattr(node, "module", None) or ""
                names = [a.name for a in node.names]
                if "scipy.constants" in ([module] + names) or (module == "scipy" and "constants" in names):
                    problems.append("%s:%d imports scipy.constants" % (path.relative_to(ROOT), node.lineno))
    return files, problems


if __name__ == "__main__":
    files, problems = scan()
    for line in problems:
        print("FAIL", line)
    if problems:
        sys.exit(1)
    print("constants ok: %d files scanned" % len(files))
