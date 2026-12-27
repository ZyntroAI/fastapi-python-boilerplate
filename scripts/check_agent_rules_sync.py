from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PATTERN = re.compile(r"<!-- SYNC:([a-z0-9-]+):start -->\n(.*?)\n<!-- SYNC:\1:end -->", re.S)

def collect_blocks(base: Path, glob: str) -> dict[str, tuple[str, Path]]:
    blocks: dict[str, tuple[str, Path]] = {}
    for path in sorted(base.glob(glob)):
        text = path.read_text(encoding="utf-8")
        for match in PATTERN.finditer(text):
            key, body = match.group(1), match.group(2).strip()
            if key in blocks and blocks[key][0] != body:
                print(f"Conflict within {base}: {key}", file=sys.stderr)
                sys.exit(1)
            blocks[key] = (body, path)
    return blocks

claude = collect_blocks(ROOT / ".claude/rules", "*.md")
copilot = collect_blocks(ROOT / ".github/instructions", "*.instructions.md")

all_keys = sorted(set(claude) | set(copilot))
failed = False
for key in all_keys:
    if key not in claude or key not in copilot:
        print(f"Missing SYNC block '{key}' in one side", file=sys.stderr)
        failed = True
    elif claude[key][0] != copilot[key][0]:
        print(f"Drift on '{key}': {claude[key][1]} != {copilot[key][1]}", file=sys.stderr)
        failed = True

if failed:
    sys.exit(1)
print(f"OK: {len(all_keys)} rule blocks in sync.")
