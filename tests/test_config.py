from pathlib import Path

import pytest
import yaml

CONFIG = Path(__file__).resolve().parents[1] / "config"
STATE_FILES = sorted((CONFIG / "states").glob("*.yaml"))


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", STATE_FILES, ids=lambda path: path.stem)
def test_state_code_matches_file_name(path):
    assert load(path)["state"] == path.stem


def test_there_are_seven_personas():
    assert len(load(CONFIG / "personas.yaml")["personas"]) == 7


def test_local_config_example_sets_data_root():
    assert load(CONFIG / "local.yaml.example")["data_root"]
