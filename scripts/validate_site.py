
import json
import re
import sys

from pathlib import Path
from urllib.parse import (
    unquote,
    urlsplit,
)
from datetime import datetime, timezone
from html.parser import HTMLParser


SITE = Path("_site")
REPORT_DIR = Path("reports")
REPORT_FILE = REPORT_DIR / "validation-report.json"


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        for key in ("href", "src"):
            value = attrs.get(key)

            if value:
                self.references.append(value)


def resolve_local_reference(reference, source):
    parsed = urlsplit(reference)

    if parsed.scheme or parsed.netloc:
        return None

    if reference.startswith("#") or not parsed.path:
        return None

    target = unquote(parsed.path)

    if target.startswith("/"):
        target = target.lstrip("/")
        candidate = SITE / target
    else:
        candidate = source.parent / target

    candidate = candidate.resolve()

    if not candidate.is_relative_to(SITE.resolve()):
        return "INVALID_PATH"

    return candidate


def validate():
    errors = []

    if not SITE.is_dir():
        errors.append("Build directory missing")

    elif not (SITE / "index.html").is_file():
        errors.append("index.html missing")

    html_files = (
        list(SITE.rglob("*.html"))
        if SITE.exists() else []
    )

    for file in html_files:
        try:
            content = file.read_text(encoding="utf-8")

            parser = SiteParser()
            parser.feed(content)

            if "<html" not in content.lower():
                errors.append(
                    f"Missing html element: {file}"
                )

            for reference in parser.references:
                target = resolve_local_reference(
                    reference, file
                )

                if target == "INVALID_PATH":
                    errors.append(
                        f"Invalid local path: {file}: {reference}"
                    )
                    continue

                if target is None:
                    continue

                if target.is_dir():
                    target = target / "index.html"

                if not target.is_file():
                    errors.append(
                        f"Broken local reference: {file}: {reference}"
                    )

        except Exception as exc:
            errors.append(f"{file}: {exc}")

    return html_files, errors


def main():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    html_files, errors = validate()

    report = {
        "version": "1.0.0",
        "status": "PASS" if not errors else "FAIL",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "site": str(SITE),
        "html_files": len(html_files),
        "error_count": len(errors),
        "errors": errors
    }

    REPORT_FILE.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=2))

    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
