from pathlib import Path

import yaml

# Automatically locate the absolute path to the project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = PROJECT_ROOT / "src" / "config" / "config.yaml"


def load_config() -> dict:
    """Loads and returns the YAML configuration file as a Python dictionary."""
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f"Configuration file not found at: {CONFIG_PATH}")

    with open(CONFIG_PATH, "r") as file:
        try:
            config = yaml.safe_load(file)
            return config
        except yaml.YAMLError as e:
            raise RuntimeError(f"Error parsing YAML configuration file: {e}")
