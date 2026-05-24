"""
Configuration management for MarkPilot-CLI.

Handles loading and merging configuration from:
1. Default built-in settings
2. .markpilot.yaml config file in current/project directory
3. CLI command-line overrides
"""

import os
from typing import Any, Dict, Optional

import yaml


# Default configuration values
DEFAULT_CONFIG: Dict[str, Any] = {
    "analyze": {
        "check_links": True,
        "seo_score": True,
        "show_structure": True,
    },
    "convert": {
        "format": "html",
        "css_template": None,
        "gfm": True,
    },
    "batch": {
        "workers": 4,
        "recursive": True,
        "extensions": [".md", ".markdown", ".mdown", ".mkd"],
    },
    "enhance": {
        "generate_toc": False,
        "normalize_headings": False,
        "fix_formatting": False,
        "add_front_matter": False,
    },
    "serve": {
        "host": "127.0.0.1",
        "port": 8080,
    },
    "output_dir": None,
}


def find_config_file(start_path: Optional[str] = None) -> Optional[str]:
    """Search for .markpilot.yaml config file starting from the given path.

    Searches from start_path upward to the root directory.

    Args:
        start_path: Directory to start searching from. Defaults to cwd.

    Returns:
        Path to the config file if found, None otherwise.
    """
    search_path = os.path.abspath(start_path or os.getcwd())
    while True:
        config_path = os.path.join(search_path, ".markpilot.yaml")
        if os.path.isfile(config_path):
            return config_path
        parent = os.path.dirname(search_path)
        if parent == search_path:
            break
        search_path = parent
    return None


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load configuration from a YAML file and merge with defaults.

    Args:
        config_path: Explicit path to a config file. If None, auto-detects.

    Returns:
        Merged configuration dictionary.
    """
    config = DEFAULT_CONFIG.copy()

    # Deep copy nested dicts
    for key, value in DEFAULT_CONFIG.items():
        if isinstance(value, dict):
            config[key] = value.copy()

    if config_path is None:
        config_path = find_config_file()

    if config_path and os.path.isfile(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            user_config = yaml.safe_load(f) or {}

        # Merge user config into defaults (shallow merge per section)
        for section, settings in user_config.items():
            if section in config and isinstance(config[section], dict):
                config[section].update(settings)
            else:
                config[section] = settings

    return config


def get_config_value(config: Dict[str, Any], dotted_key: str, default: Any = None) -> Any:
    """Retrieve a nested config value using dot notation.

    Args:
        config: The configuration dictionary.
        dotted_key: Key path like 'analyze.check_links'.
        default: Default value if key is not found.

    Returns:
        The configuration value or default.
    """
    keys = dotted_key.split(".")
    value = config
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default
    return value
