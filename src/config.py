
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"



def load_config():

    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    try:
        with open(CONFIG_PATH, "r") as file:
            config = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON in config.json: {error}"
        ) from error

    validate_config(config)

    return config


def validate_config(config):

    
    required_settings = {
        "folders": ["monitor", "organized", "backups"],
        "monitoring": ["check_interval"],
        "file_handling": ["stability_timeout", "hash_retries"],
        "backup": ["retention_days", "max_storage_mb"]
    }

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a dictionary")

    for section in ["folders", "monitoring", "file_handling", "backup"]:
        if section in config and not isinstance(config[section], dict):
            raise ValueError(f"Configuration section must be a dictionary: {section}")
   
    for section, settings in required_settings.items():

        if section not in config:
            raise ValueError(f"Missing configuration section: {section}")

        for setting in settings:
            if setting not in config[section]:
                raise ValueError(f"Missing setting: {section}.{setting}")

    if type(config["monitoring"]["check_interval"]) is not int or config["monitoring"]["check_interval"] <= 0:
        raise ValueError("check_interval must be a positive integer")
    
    if type(config["file_handling"]["stability_timeout"]) not in (int, float) or config["file_handling"]["stability_timeout"] <= 0:
        raise ValueError("stability_timeout must be positive")

    if type(config["file_handling"]["hash_retries"]) is not int or config["file_handling"]["hash_retries"] <= 0:
        raise ValueError("hash_retries must be a positive integer")

    if type(config["backup"]["max_storage_mb"]) not in (int, float) or config["backup"]["max_storage_mb"] <= 0:
        raise ValueError("max_storage_mb must be a positive number")

    if type(config["backup"]["retention_days"]) is not int or config["backup"]["retention_days"] <= 0:
        raise ValueError("retention_days must be a positive integer")
    
    for folder_name, folder_path in config["folders"].items():

        if not isinstance(folder_path, str) or not folder_path.strip():
            raise ValueError(
                f"Invalid folder path: {folder_name}"
            )

CONFIG = load_config()
