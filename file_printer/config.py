"""
Configuration management for File Printer.

Handles loading and saving printer configuration from multiple sources:
1. Command-line arguments (highest priority)
2. Local config file (./file_printer.yaml)
3. User config file (~/.config/file_printer/config.yaml)
4. Environment variable FILE_PRINTER_DEFAULT
5. System default printer (lowest priority)
"""

import os
import sys
from pathlib import Path
from typing import Optional

import yaml


def get_config_paths() -> list[Path]:
    """Get list of config file paths in order of priority."""
    paths = [
        Path.cwd() / "file_printer.yaml",
        Path.cwd() / ".file_printer.yaml",
    ]
    
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            paths.append(Path(appdata) / "file_printer" / "config.yaml")
    else:
        # Linux/macOS XDG config
        xdg_config = os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")
        paths.append(Path(xdg_config) / "file_printer" / "config.yaml")
        paths.append(Path.home() / ".file_printer.yaml")
    
    return paths


def load_config() -> dict:
    """
    Load configuration from the first available config file.
    
    Returns:
        dict: Configuration dictionary with printer settings.
    """
    config = {
        "default_printer": None,
        "printers": {},
        "timeout": 30,
        "verbose": False,
    }
    
    for config_path in get_config_paths():
        if config_path.exists():
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    file_config = yaml.safe_load(f) or {}
                    config.update(file_config)
                    config["_config_file"] = str(config_path)
                    break
            except (yaml.YAMLError, OSError) as e:
                print(f"Warning: Failed to load config from {config_path}: {e}", 
                      file=sys.stderr)
    
    # Environment variable override
    env_printer = os.environ.get("FILE_PRINTER_DEFAULT")
    if env_printer and not config.get("default_printer"):
        config["default_printer"] = env_printer
    
    return config


def save_config(config: dict, path: Optional[Path] = None) -> Path:
    """
    Save configuration to a file.
    
    Args:
        config: Configuration dictionary to save.
        path: Optional path to save to. Uses default user config if not specified.
    
    Returns:
        Path: The path where config was saved.
    """
    if path is None:
        if sys.platform == "win32":
            appdata = os.environ.get("APPDATA", "")
            if appdata:
                path = Path(appdata) / "file_printer" / "config.yaml"
            else:
                path = Path.cwd() / "file_printer.yaml"
        else:
            xdg_config = os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")
            path = Path(xdg_config) / "file_printer" / "config.yaml"
    
    # Remove internal keys before saving
    save_config = {k: v for k, v in config.items() if not k.startswith("_")}
    
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(save_config, f, default_flow_style=False, sort_keys=False)
    
    return path


def get_default_printer(config: dict) -> Optional[str]:
    """
    Get the default printer name from configuration.
    
    Args:
        config: Configuration dictionary.
    
    Returns:
        Optional[str]: Default printer name or None.
    """
    return config.get("default_printer")


def create_sample_config() -> str:
    """
    Generate a sample configuration file content.
    
    Returns:
        str: Sample YAML configuration.
    """
    sample = """# File Printer Configuration
# Place this file in one of the following locations:
#   - ./file_printer.yaml (current directory)
#   - ~/.config/file_printer/config.yaml (Linux/macOS)
#   - %APPDATA%/file_printer/config.yaml (Windows)

# Default printer to use when -p/--printer is not specified
default_printer: "Zebra_ZD420"

# Named printer aliases for convenience
printers:
  label:
    name: "Zebra_ZD420"
    description: "Label printer in warehouse"
  office:
    name: "HP_LaserJet_Pro"
    description: "Office laser printer"

# Print job timeout in seconds
timeout: 30

# Enable verbose output by default
verbose: false
"""
    return sample
