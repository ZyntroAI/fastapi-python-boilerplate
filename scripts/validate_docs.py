from future import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(file).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
ADR_DIR = DOCS_DIR / "adr"
ADR_INDEX = ADR_DIR / "README.md"

MARKDOWN_LINK_RE = re.compile(
r"(?<!!)[[^]]]((?:<([^>]+)>|([^\s)]+))(?:\s+['"].?['"])?)"
)

ADR_REFERENCE_RE = re.compile(
r"[(\d{4})]((\d{4}-[a-zA-Z0-9_-]+.md))"
)

EXCLUDED_DIRS = {
".git",
".venv",
"venv",
"node_modules",
"vendor",
"dist",
"build",
"pycache",
}

def markdown_files() -> list[Path]:
"""Return Markdown files while excluding generated directories."""
files: list[Path] = []

for path in ROOT.rglob("*.md"):
    if any(part in EXCLUDED_DIRS for part in path.parts):
        continue
    files.append(path)

return sorted(files)

def check_internal_links(files: list[Path]) -> list[str]:
"""Check relative Markdown links that point to local files."""
errors: list[str] = []

for source in files:
    content = source.read_text(encoding="utf-8")

    for match in MARKDOWN_LINK_RE.finditer(content):
        target = match.group(1) or match.group(2)

        if not target:
            continue

        parsed = urlsplit(target)

        # External URLs, mail links, and page-only anchors are skipped.
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue

        decoded_path = unquote(parsed.path)

        if decoded_path.startswith("/"):
            destination = ROOT / decoded_path.lstrip("/")
        else:
            destination = source.parent / decoded_path

        destination = destination.resolve()

        try:
            destination.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(
                f"{source.relative_to(ROOT)}: link escapes repository: {target}"
            )
            continue

        if not destination.exists():
            errors.append(
                f"{source.relative_to(ROOT)}: broken link: {target}"
            )

return errors

def check_adr_index() -> list[str]:
"""Check ADR index references and corresponding files."""
errors: list[str] = []

if not ADR_INDEX.is_file():
    return [f"Missing ADR index: {ADR_INDEX.relative_to(ROOT)}"]

content = ADR_INDEX.read_text(encoding="utf-8")
seen_numbers: set[str] = set()

for match in ADR_REFERENCE_RE.finditer(content):
    number, filename = match.groups()

    if filename[:4] != number:
        errors.append(
            f"ADR number mismatch: [{number}] references {filename}"
        )

    if number in seen_numbers:
        errors.append(f"Duplicate ADR index entry: {number}")

    seen_numbers.add(number)

    if not (ADR_DIR / filename).is_file():
        errors.append(f"ADR file does not exist: {filename}")

return errors

def check_required_files() -> list[str]:
"""Check baseline project documentation and configuration files."""
required = [
"README.md",
"SECURITY.md",
"CONTRIBUTING.md",
"docs/adr/README.md",
"docs/adr/ADR_TEMPLATE.md",
]

return [
    f"Missing required file: {relative_path}"
    for relative_path in required
    if not (ROOT / relative_path).is_file()
]

def main() -> int:
files = markdown_files()

errors = (
    check_internal_links(files)
    + check_adr_index()
    + check_required_files()
)

if errors:
    print("Documentation validation failed:")
    for error in errors:
        print(f" - {error}")
    return 1

print(f"Documentation validation passed: {len(files)} Markdown files checked.")
return 0

if name == "main":
sys.exit(main())
