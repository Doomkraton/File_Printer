"""
Tests for configuration management.
"""

import os
import tempfile
from pathlib import Path

import pytest

from file_printer.config import (
    load_config,
    save_config,
    create_sample_config,
    get_config_paths,
)


class TestConfigPaths:
    """Tests for config path discovery."""

    def test_get_config_paths_returns_list(self):
        """Test that config paths returns a non-empty list."""
        paths = get_config_paths()
        assert isinstance(paths, list)
        assert len(paths) > 0

    def test_get_config_paths_are_path_objects(self):
        """Test that all config paths are Path objects."""
        paths = get_config_paths()
        for path in paths:
            assert isinstance(path, Path)


class TestLoadConfig:
    """Tests for config loading."""

    def test_load_config_returns_dict(self):
        """Test that load_config returns a dictionary."""
        config = load_config()
        assert isinstance(config, dict)

    def test_load_config_has_defaults(self):
        """Test that load_config includes default values."""
        config = load_config()
        assert "timeout" in config
        assert "verbose" in config

    def test_load_config_from_file(self, tmp_path, monkeypatch):
        """Test loading config from a file."""
        config_file = tmp_path / "file_printer.yaml"
        config_file.write_text("""
default_printer: "TestPrinter"
timeout: 60
verbose: true
""")
        
        # Change to temp directory
        monkeypatch.chdir(tmp_path)
        
        config = load_config()
        assert config["default_printer"] == "TestPrinter"
        assert config["timeout"] == 60
        assert config["verbose"] is True

    def test_load_config_env_variable(self, monkeypatch):
        """Test that environment variable sets default printer."""
        monkeypatch.setenv("FILE_PRINTER_DEFAULT", "EnvPrinter")
        
        # Temporarily move to a directory without config
        with tempfile.TemporaryDirectory() as tmp_dir:
            monkeypatch.chdir(tmp_dir)
            config = load_config()
            
            # Env should only be used if no config default
            if not config.get("_config_file"):
                assert config["default_printer"] == "EnvPrinter"


class TestSaveConfig:
    """Tests for config saving."""

    def test_save_config_creates_file(self, tmp_path):
        """Test that save_config creates a config file."""
        config_path = tmp_path / "test_config.yaml"
        config = {"default_printer": "TestPrinter", "timeout": 30}
        
        result_path = save_config(config, config_path)
        
        assert result_path == config_path
        assert config_path.exists()

    def test_save_config_creates_directories(self, tmp_path):
        """Test that save_config creates parent directories."""
        config_path = tmp_path / "subdir" / "nested" / "config.yaml"
        config = {"default_printer": "TestPrinter"}
        
        save_config(config, config_path)
        
        assert config_path.exists()

    def test_save_config_excludes_internal_keys(self, tmp_path):
        """Test that internal keys are not saved."""
        config_path = tmp_path / "config.yaml"
        config = {
            "default_printer": "TestPrinter",
            "_config_file": "/some/path",
            "_internal": "value",
        }
        
        save_config(config, config_path)
        
        content = config_path.read_text()
        assert "_config_file" not in content
        assert "_internal" not in content
        assert "TestPrinter" in content


class TestSampleConfig:
    """Tests for sample config generation."""

    def test_create_sample_config_returns_string(self):
        """Test that create_sample_config returns a string."""
        sample = create_sample_config()
        assert isinstance(sample, str)

    def test_create_sample_config_is_valid_yaml(self):
        """Test that sample config is valid YAML."""
        import yaml
        
        sample = create_sample_config()
        # Should not raise exception
        parsed = yaml.safe_load(sample)
        assert isinstance(parsed, dict)

    def test_create_sample_config_has_expected_keys(self):
        """Test that sample config has expected structure."""
        import yaml
        
        sample = create_sample_config()
        parsed = yaml.safe_load(sample)
        
        assert "default_printer" in parsed
        assert "printers" in parsed
        assert "timeout" in parsed
