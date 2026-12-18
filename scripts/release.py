"""Wydania modułów: tag `module-<nazwa>/vX.Y.Z` i opis z CHANGELOG (tylko biblioteka standardowa).

    python scripts/release.py pending              moduły, których wersja z manifestu nie ma jeszcze tagu
    python scripts/release.py notes <moduł>        sekcja CHANGELOG dla wersji z manifestu
    python scripts/release.py check-bump <baza>    PR: zmieniony moduł ma nową wersję i wpis w CHANGELOG

Wywoływany przez .github/workflows/release.yml (po merge do main) i ci.yml (w PR).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def modules() -> list[str]:
    return sorted(p.name for p in ROOT.glob("module-*") if (p / "ck-module.json").is_file())


def version(name: str, ref: str | None = None) -> str | None:
    """Wersja z manifestu w katalogu roboczym albo w commicie `ref` (None, gdy modułu tam nie ma)."""
    try:
        text = (git("show", f"{ref}:{name}/ck-module.json") if ref
                else (ROOT / name / "ck-module.json").read_text(encoding="utf-8"))
    except (subprocess.CalledProcessError, OSError):
        return None
    v = json.loads(text).get("version")
    if not isinstance(v, str) or not VERSION_RE.match(v):
        raise SystemExit(f"{name}/ck-module.json: niepoprawna wersja {v!r}")
    return v


def tag(name: str, v: str) -> str:
    return f"{name}/v{v}"


def notes(name: str, v: str) -> str | None:
    """Treść sekcji `## [v]` z CHANGELOG.md modułu (bez nagłówka)."""
    path = ROOT / name / "CHANGELOG.md"
    if not path.is_file():
        return None
    out, inside = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = re.match(rf"^##\s+\[?v?{re.escape(v)}\]?(\s|$)", line) is not None
            continue
        if inside:
            out.append(line)
    text = "\n".join(out).strip()
    return text or None


def pending() -> list[str]:
    have = set(git("tag", "--list", "module-*").split())
    return [tag(n, v) for n in modules() if (v := version(n)) and tag(n, v) not in have]


def check_bump(base: str) -> list[str]:
    changed = {p.split("/", 1)[0] for p in git("diff", "--name-only", f"{base}...HEAD").split()}
    errors = []
    for n in modules():
        if n not in changed:
            continue
        old, new = version(n, base), version(n)
        if old == new:
            errors.append(f"{n}: pliki się zmieniły, a wersja w ck-module.json nadal {new}; podbij ją (SemVer)")
        elif notes(n, new) is None:
            errors.append(f"{n}: brak sekcji ## [{new}] w {n}/CHANGELOG.md")
    return errors


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else ""
    if cmd == "pending":
        print("\n".join(pending()))
        return 0
    if cmd == "notes" and len(argv) == 2:
        n = argv[1]
        v = version(n)
        text = notes(n, v) if v else None
        if text is None:
            print(f"{n}: brak sekcji ## [{v}] w CHANGELOG.md", file=sys.stderr)
            return 1
        print(text)
        return 0
    if cmd == "check-bump" and len(argv) == 2:
        errors = check_bump(argv[1])
        for e in errors:
            print(f"✗ {e}", file=sys.stderr)
        if not errors:
            print("✓ zmienione moduły mają nową wersję i wpis w CHANGELOG")
        return 1 if errors else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
