"""
Tests for file type detection and printer utilities.
"""

import tempfile
from pathlib import Path

import pytest

from file_printer.printer import detect_file_type


class TestDetectFileType:
    """Tests for file type detection."""

    def test_detect_zpl_by_extension(self, tmp_path):
        """Test ZPL detection by .zpl extension."""
        zpl_file = tmp_path / "label.zpl"
        zpl_file.write_text("^XA^FO50,50^ADN,36,20^FDHello World^FS^XZ")
        
        assert detect_file_type(zpl_file) == "zpl"

    def test_detect_zpl_by_extension_uppercase(self, tmp_path):
        """Test ZPL detection with uppercase extension."""
        zpl_file = tmp_path / "label.ZPL"
        zpl_file.write_text("^XA^FO50,50^ADN,36,20^FDHello World^FS^XZ")
        
        assert detect_file_type(zpl_file) == "zpl"

    def test_detect_zplii_by_extension(self, tmp_path):
        """Test ZPLII detection by .zplii extension."""
        zpl_file = tmp_path / "label.zplii"
        zpl_file.write_text("^XA^FO50,50^ADN,36,20^FDHello World^FS^XZ")
        
        assert detect_file_type(zpl_file) == "zpl"

    def test_detect_epl_by_extension(self, tmp_path):
        """Test EPL detection by .epl extension."""
        epl_file = tmp_path / "label.epl"
        epl_file.write_text("N\nA50,50,0,1,1,1,N,\"Hello World\"\nP1\n")
        
        assert detect_file_type(epl_file) == "epl"

    def test_detect_pdf_by_extension(self, tmp_path):
        """Test PDF detection by .pdf extension."""
        pdf_file = tmp_path / "document.pdf"
        pdf_file.write_bytes(b"%PDF-1.4 fake pdf content")
        
        assert detect_file_type(pdf_file) == "pdf"

    def test_detect_zpl_by_content(self, tmp_path):
        """Test ZPL detection by content when extension is unknown."""
        file = tmp_path / "unknown.txt"
        file.write_text("^XA^FO50,50^ADN,36,20^FDHello World^FS^XZ")
        
        assert detect_file_type(file) == "zpl"

    def test_detect_pdf_by_content(self, tmp_path):
        """Test PDF detection by content (magic bytes)."""
        file = tmp_path / "unknown.bin"
        file.write_bytes(b"%PDF-1.4\n...")
        
        assert detect_file_type(file) == "pdf"

    def test_detect_epl_by_content(self, tmp_path):
        """Test EPL detection by content."""
        file = tmp_path / "unknown.txt"
        file.write_text("N\nA50,50,0,1,1,1,N,\"Hello World\"\nP1\n")
        
        assert detect_file_type(file) == "epl"

    def test_detect_unknown(self, tmp_path):
        """Test unknown file type detection."""
        file = tmp_path / "random.dat"
        file.write_bytes(b"\x00\x01\x02\x03random binary data")
        
        assert detect_file_type(file) == "unknown"


class TestPrinterValidation:
    """Tests for printer validation."""

    def test_validate_nonexistent_printer(self):
        """Test validation of non-existent printer returns False."""
        from file_printer.printer import validate_printer
        
        # This should return False for a printer that definitely doesn't exist
        result = validate_printer("NonExistentPrinter12345")
        assert result is False


class TestPrinterListing:
    """Tests for printer listing functionality."""

    def test_get_available_printers_returns_list(self):
        """Test that get_available_printers returns a list."""
        from file_printer.printer import get_available_printers, PrinterError
        
        try:
            printers = get_available_printers()
            assert isinstance(printers, list)
        except PrinterError:
            # It's OK if printing system is not available in test environment
            pytest.skip("Printing system not available")
