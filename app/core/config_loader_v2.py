
# app/core/config_loader_v2.py

import json
from pathlib import Path


CONFIG_PATH = Path("config/settings.json")


def load_config() -> dict:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(CONFIG_PATH)

    with CONFIG_PATH.open(
        "r",
        encoding="utf-8",
    ) as file:
        config = json.load(file)

    return config
