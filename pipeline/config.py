"""Load the repository's config files."""

from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = REPO_ROOT / "config"


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_state(state: str) -> dict:
    return load_yaml(CONFIG_DIR / "states" / f"{state}.yaml")


def data_root(config_dir: Path = CONFIG_DIR) -> Path:
    """The data folder set in config/local.yaml (see config/local.yaml.example)."""
    local = config_dir / "local.yaml"
    if not local.is_file():
        raise SystemExit("config/local.yaml is missing; copy config/local.yaml.example to it")
    return Path(load_yaml(local)["data_root"]).expanduser()


def sources(state_config: dict) -> list[dict]:
    """Every downloadable source in a state config: each block that has an id and a url."""
    found = []

    def walk(node):
        if isinstance(node, dict):
            if "id" in node and "url" in node:
                found.append(node)
                return
            for value in node.values():
                walk(value)

    walk(state_config)
    return found


def raw_path(root: Path, source: dict) -> Path:
    return root / "raw" / source["id"] / source["file"]
