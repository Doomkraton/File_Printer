"""
Tests for CLI functionality.
"""

import pytest

from file_printer.cli import create_parser, main


class TestParser:
    """Tests for argument parser."""

    def test_parser_creation(self):
        """Test that parser can be created."""
        parser = create_parser()
        assert parser is not None

    def test_parser_file_argument(self):
        """Test parsing file argument."""
        parser = create_parser()
        args = parser.parse_args(["test.zpl"])
        
        assert args.file.name == "test.zpl"

    def test_parser_printer_option(self):
        """Test parsing printer option."""
        parser = create_parser()
        args = parser.parse_args(["test.zpl", "-p", "MyPrinter"])
        
        assert args.printer == "MyPrinter"

    def test_parser_copies_option(self):
        """Test parsing copies option."""
        parser = create_parser()
        args = parser.parse_args(["test.zpl", "-c", "5"])
        
        assert args.copies == 5

    def test_parser_verbose_option(self):
        """Test parsing verbose option."""
        parser = create_parser()
        args = parser.parse_args(["test.zpl", "-v"])
        
        assert args.verbose is True

    def test_parser_timeout_option(self):
        """Test parsing timeout option."""
        parser = create_parser()
        args = parser.parse_args(["test.zpl", "-t", "60"])
        
        assert args.timeout == 60

    def test_parser_list_printers(self):
        """Test parsing --list-printers flag."""
        parser = create_parser()
        args = parser.parse_args(["--list-printers"])
        
        assert args.list_printers is True

    def test_parser_init_config(self):
        """Test parsing --init-config flag."""
        parser = create_parser()
        args = parser.parse_args(["--init-config"])
        
        assert args.init_config is True

    def test_parser_set_default(self):
        """Test parsing --set-default option."""
        parser = create_parser()
        args = parser.parse_args(["--set-default", "MyPrinter"])
        
        assert args.set_default == "MyPrinter"


class TestMain:
    """Tests for main entry point."""

    def test_main_no_args_returns_1(self, capsys):
        """Test that main with no args returns error code."""
        result = main([])
        assert result == 1

    def test_main_nonexistent_file_returns_1(self, capsys):
        """Test that main with non-existent file returns error."""
        result = main(["nonexistent_file.zpl", "-p", "SomePrinter"])
        
        assert result == 1
        captured = capsys.readouterr()
        assert "not found" in captured.err.lower() or "error" in captured.err.lower()

    def test_main_help(self, capsys):
        """Test that --help works."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--help"])
        
        assert exc_info.value.code == 0

    def test_main_version(self, capsys):
        """Test that --version works."""
        with pytest.raises(SystemExit) as exc_info:
            main(["--version"])
        
        assert exc_info.value.code == 0
