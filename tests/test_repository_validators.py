from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import validate_docs
from scripts import validate_repository

class DocumentationValidatorTests(unittest.TestCase):

def test_detects_broken_internal_link(self):
    with TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        docs = root / "docs"
        docs.mkdir()

        readme = docs / "README.md"
        readme.write_text(
            "[Missing](missing.md)\n",
            encoding="utf-8",
        )

        with patch.object(validate_docs, "ROOT", root):
            errors = validate_docs.check_internal_links([readme])

        self.assertTrue(
            any("broken link" in error for error in errors)
        )

def test_accepts_existing_internal_link(self):
    with TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        docs = root / "docs"
        docs.mkdir()

        target = docs / "guide.md"
        target.write_text("# Guide\n", encoding="utf-8")

        source = docs / "README.md"
        source.write_text(
            "[Guide](guide.md)\n",
            encoding="utf-8",
        )

        with patch.object(validate_docs, "ROOT", root):
            errors = validate_docs.check_internal_links([source])

        self.assertEqual(errors, [])

def test_detects_missing_adr_file(self):
    with TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        adr_dir = root / "docs" / "adr"
        adr_dir.mkdir(parents=True)

        index = adr_dir / "README.md"
        index.write_text(
            "[0001](0001-missing-decision.md)\n",
            encoding="utf-8",
        )

        with (
            patch.object(validate_docs, "ROOT", root),
            patch.object(validate_docs, "ADR_DIR", adr_dir),
            patch.object(validate_docs, "ADR_INDEX", index),
        ):
            errors = validate_docs.check_adr_index()

        self.assertTrue(
            any("does not exist" in error for error in errors)
        )

def test_repository_validator_detects_missing_paths(self):
    with TemporaryDirectory() as temp_dir:
        with patch.object(
            validate_repository,
            "ROOT",
            Path(temp_dir),
        ):
            errors = validate_repository.validate_paths()

        self.assertTrue(errors)

if name == "main":
unittest.main()
