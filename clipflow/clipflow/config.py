import os
import sys
from pathlib import Path
from typing import Optional

import click
import yaml

CONFIG_DIR = Path.home() / ".clipflow"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
DEFAULT_CONFIG = {
    "database": {"path": str(CONFIG_DIR / "clipflow.db")},
    "capture": {"enabled": True, "interval": 0.5},
    "cloud": {"enabled": False, "url": "", "sync_interval": 60},
    "embedder": {"model": "all-MiniLM-L6-v2", "device": "cpu"},
    "session": {"gap_threshold": 120, "app_gap_threshold": 30},
}


class Config:
    _instance: Optional["Config"] = None
    _config: dict = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self) -> None:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE) as f:
                self._config = yaml.safe_load(f) or {}
        else:
            CONFIG_DIR.mkdir(parents=True, exist_ok=True)
            self._config = DEFAULT_CONFIG.copy()
            self.save()

    def save(self) -> None:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, "w") as f:
            yaml.dump(self._config, f, default_flow_style=False)

    def get(self, key: str, default=None):
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
            if value is None:
                return default
        return value

    def set(self, key: str, value) -> None:
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()

    @property
    def database_path(self) -> str:
        return self.get("database.path", str(CONFIG_DIR / "clipflow.db"))

    @property
    def capture_enabled(self) -> bool:
        return self.get("capture.enabled", True)

    @property
    def capture_interval(self) -> float:
        return self.get("capture.interval", 0.5)

    @property
    def cloud_enabled(self) -> bool:
        return self.get("cloud.enabled", False)

    @property
    def cloud_url(self) -> str:
        return self.get("cloud.url", "")

    @property
    def embedder_model(self) -> str:
        return self.get("embedder.model", "all-MiniLM-L6-v2")

    @property
    def embedder_device(self) -> str:
        return self.get("embedder.device", "cpu")


config = Config()


def get_config() -> Config:
    return config


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """ClipFlow - Semantic clipboard memory manager"""
    pass


def main():
    from clipflow.cli.commands import cli as cli_commands
    cli_commands()
