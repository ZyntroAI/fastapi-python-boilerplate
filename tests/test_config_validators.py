from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import validate_configs
from scripts import validate_python

class ConfigValidatorTests(unittest.TestCase):

def test_valid_yaml_passes(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "config.yml"
        path.write_text(
            "name: example\njobs:\n  test:\n    runs-on: ubuntu-latest\n",
            encoding="utf-8",
        )

        with patch.object(
            validate_configs,
            "find_files",
            return_value=[path],
        ):
            errors = validate_configs.validate_yaml()

        self.assertEqual(errors, [])

def test_invalid_yaml_fails(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "invalid.yml"
        path.write_text(
            "name: example\njobs:\n  test:\n    - invalid: [\n",
            encoding="utf-8",
        )

        with patch.object(
            validate_configs,
            "find_files",
            return_value=[path],
        ):
            errors = validate_configs.validate_yaml()

        self.assertTrue(errors)

def test_valid_json_passes(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "config.json"
        path.write_text(
            '{"name": "example", "enabled": true}',
            encoding="utf-8",
        )

        with patch.object(
            validate_configs,
            "find_files",
            return_value=[path],
        ):
            errors = validate_configs.validate_json()

        self.assertEqual(errors, [])

def test_invalid_json_fails(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "invalid.json"
        path.write_text(
            '{"name": "example",}',
            encoding="utf-8",
        )

        with patch.object(
            validate_configs,
            "find_files",
            return_value=[path],
        ):
            errors = validate_configs.validate_json()

        self.assertTrue(errors)

def test_valid_python_passes(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "valid.py"
        path.write_text(
            "def hello():\n    return 'hello'\n",
            encoding="utf-8",
        )

        with patch.object(
            validate_python,
            "find_python_files",
            return_value=[path],
        ):
            errors = validate_python.validate_python_files()

        self.assertEqual(errors, [])

def test_invalid_python_fails(self):
    with TemporaryDirectory() as temp_dir:
        path = Path(temp_dir) / "invalid.py"
        path.write_text(
            "def broken(\n    return True\n",
            encoding="utf-8",
        )

        with patch.object(
            validate_python,
            "find_python_files",
            return_value=[path],
        ):
            errors = validate_python.validate_python_files()

        self.assertTrue(errors)

if name == "main":
unittest.main()
