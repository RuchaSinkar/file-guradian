
import sys
import json
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import config


def valid_config():
    return {
        "folders": {
            "monitor": "test_folder",
            "organized": "organized",
            "backups": "backups"
        },
        "monitoring": {
            "check_interval": 30
        },
        "file_handling": {
            "stability_timeout": 15,
            "hash_retries": 3
        },
        "backup": {
            "retention_days": 30,
            "max_storage_mb": 500
        }
    }


def test_valid_configuration():
    config.validate_config(valid_config())


def test_missing_section():
    data = valid_config()
    del data["folders"]

    with pytest.raises(ValueError, match="Missing configuration section"):
        config.validate_config(data)


def test_missing_setting():
    data = valid_config()
    del data["folders"]["monitor"]

    with pytest.raises(ValueError, match="Missing setting"):
        config.validate_config(data)


def test_invalid_folder_path():
    data = valid_config()
    data["folders"]["monitor"] = ""

    with pytest.raises(ValueError, match="Invalid folder path"):
        config.validate_config(data)


def test_invalid_check_interval():
    data = valid_config()
    data["monitoring"]["check_interval"] = 0

    with pytest.raises(ValueError, match="check_interval"):
        config.validate_config(data)


def test_invalid_stability_timeout():
    data = valid_config()
    data["file_handling"]["stability_timeout"] = -5

    with pytest.raises(ValueError, match="stability_timeout"):
        config.validate_config(data)


def test_invalid_hash_retries():
    data = valid_config()
    data["file_handling"]["hash_retries"] = 0

    with pytest.raises(ValueError, match="hash_retries"):
        config.validate_config(data)


def test_boolean_check_interval_is_rejected():
    data = valid_config()
    data["monitoring"]["check_interval"] = True

    with pytest.raises(ValueError):
        config.validate_config(data)


def test_malformed_json(tmp_path, monkeypatch):
    config_file = tmp_path / "config.json"
    config_file.write_text("{invalid json")

    monkeypatch.setattr(config, "CONFIG_PATH", config_file)

    with pytest.raises(ValueError, match="Invalid JSON"):
        config.load_config()


def test_missing_config_file(tmp_path, monkeypatch):
    config_file = tmp_path / "missing.json"

    monkeypatch.setattr(config, "CONFIG_PATH", config_file)

    with pytest.raises(FileNotFoundError):
        config.load_config()

def test_config_must_be_dictionary():
    with pytest.raises(ValueError):
        config.validate_config([])


def test_folders_must_be_dictionary():
    data = valid_config()
    data["folders"] = []

    with pytest.raises(ValueError):
        config.validate_config(data)


def test_backup_must_be_dictionary():
    data = valid_config()
    data["backup"] = None

    with pytest.raises(ValueError):
        config.validate_config(data)