# File Printer

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey.svg)]()

A cross-platform command-line utility for printing ZPL, EPL, and PDF files to specified printers. Designed for label printing workflows in warehouses, manufacturing, and logistics environments.

## Features

- **Multi-format support**: Print ZPL (Zebra), EPL (Eltron), and PDF files
- **Cross-platform**: Works on Windows and Linux
- **Flexible printer selection**: 
  - Command-line argument
  - Configuration file with printer aliases
  - Environment variable
  - System default printer fallback
- **Batch printing**: Print multiple copies with a single command
- **Auto-detection**: Automatically detects file type by extension or content
- **Raw printing**: Sends label files directly to printers without driver processing

## Installation

### From PyPI (recommended)

```bash
pip install file-printer
```

### From source

```bash
git clone https://github.com/jacekfolwarczny/file-printer.git
cd file-printer
pip install .
```

### Development installation

```bash
git clone https://github.com/jacekfolwarczny/file-printer.git
cd file-printer
pip install -e ".[dev]"
```

## Quick Start

```bash
# List available printers
file-printer --list-printers

# Print a ZPL label to specific printer
file-printer label.zpl -p Zebra_ZD420

# Print a PDF document
file-printer document.pdf -p HP_LaserJet

# Print 3 copies
file-printer label.zpl -c 3

# Use default printer (from config or system)
file-printer label.zpl
```

## Usage

```
usage: file-printer [-h] [-p PRINTER] [-c COPIES] [-t TIMEOUT] [-v] [--version]
                    [--list-printers] [--init-config] [--show-config]
                    [--set-default PRINTER]
                    [file]

Cross-platform ZPL, EPL, and PDF printing utility

positional arguments:
  file                  File to print (ZPL, EPL, or PDF)

options:
  -h, --help            show this help message and exit
  -p, --printer PRINTER
                        Printer name (uses default if not specified)
  -c, --copies COPIES   Number of copies to print (default: 1)
  -t, --timeout TIMEOUT
                        Print job timeout in seconds (default: 30)
  -v, --verbose         Enable verbose output
  --version             show program's version number and exit
  --list-printers       List all available printers
  --init-config         Create a sample configuration file
  --show-config         Show current configuration
  --set-default PRINTER
                        Set default printer in config file
```

## Configuration

File Printer looks for configuration in the following locations (in order):

1. `./file_printer.yaml` (current directory)
2. `~/.config/file_printer/config.yaml` (Linux)
3. `%APPDATA%/file_printer/config.yaml` (Windows)

### Create a config file

```bash
file-printer --init-config
```

### Sample configuration

```yaml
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
```

### Using printer aliases

```bash
# Use the "label" alias defined in config
file-printer shipping_label.zpl -p label
```

### Environment variable

Set a default printer via environment variable:

```bash
# Linux/macOS
export FILE_PRINTER_DEFAULT="Zebra_ZD420"

# Windows (PowerShell)
$env:FILE_PRINTER_DEFAULT = "Zebra_ZD420"

# Windows (CMD)
set FILE_PRINTER_DEFAULT=Zebra_ZD420
```

## Supported File Formats

| Format | Extensions | Description |
|--------|------------|-------------|
| ZPL | `.zpl`, `.zplii` | Zebra Programming Language for Zebra label printers |
| EPL | `.epl`, `.epl2` | Eltron Programming Language for legacy label printers |
| PDF | `.pdf` | Portable Document Format |

### File type detection

File Printer attempts to detect the file type by:
1. File extension
2. File content (magic bytes/signatures)

Unknown file types will be sent as raw data to the printer.

## Platform-Specific Notes

### Windows

- Uses PowerShell for printer enumeration
- Raw printing via network share path (`\\localhost\PrinterName`)
- PDF printing uses SumatraPDF (recommended) or system default PDF handler

**Recommended**: Install [SumatraPDF](https://www.sumatrapdfreader.org/) for reliable PDF printing.

### Linux

- Requires CUPS (Common Unix Printing System)
- Uses `lpr` command for printing
- Raw printing with `-o raw` option

**Install CUPS** (if not already installed):

```bash
# Debian/Ubuntu
sudo apt install cups

# Fedora
sudo dnf install cups

# Arch Linux
sudo pacman -S cups
```

## Use Cases

### Warehouse Label Printing

```bash
# Print shipping labels from barcode scanner input
file-printer /labels/SKU12345.zpl -p warehouse_zebra

# Batch print with multiple copies
file-printer pallet_label.zpl -p warehouse_zebra -c 4
```

### Integration with Scripts

```python
import subprocess

def print_label(label_file: str, printer: str = None):
    cmd = ["file-printer", label_file]
    if printer:
        cmd.extend(["-p", printer])
    subprocess.run(cmd, check=True)

print_label("order_123.zpl", "Zebra_ZD420")
```

### Batch File (Windows)

```batch
@echo off
file-printer %1 -p Zebra_ZD420
```

### Shell Script (Linux)

```bash
#!/bin/bash
file-printer "$1" -p Zebra_ZD420
```

## Troubleshooting

### Printer not found

```bash
# List available printers
file-printer --list-printers

# Check verbose output
file-printer label.zpl -p MyPrinter -v
```

### Permission denied (Linux)

```bash
# Add user to lpadmin group
sudo usermod -a -G lpadmin $USER
# Log out and back in for changes to take effect
```

### PDF not printing (Windows)

Install [SumatraPDF](https://www.sumatrapdfreader.org/) for reliable silent PDF printing.

### CUPS not running (Linux)

```bash
sudo systemctl start cups
sudo systemctl enable cups
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

This project is licensed under the MIT License - see the [LICENSE.md](LICENSE.md) file for details.

## Acknowledgments

- Zebra Technologies for ZPL documentation
- CUPS project for Linux printing infrastructure
