"""
Command-line interface for File Printer.
"""

import argparse
import sys
from pathlib import Path

from . import __version__, __description__
from .config import load_config, save_config, create_sample_config, get_config_paths
from .printer import (
    PrinterError,
    get_available_printers,
    get_default_printer,
    print_file,
    validate_printer,
    detect_file_type,
)


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="file-printer",
        description=__description__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  file-printer label.zpl                     # Print to default printer
  file-printer label.zpl -p Zebra_ZD420      # Print to specific printer
  file-printer document.pdf -c 3             # Print 3 copies
  file-printer --list-printers               # List available printers
  file-printer --init-config                 # Create sample config file

Supported file formats:
  - ZPL  (.zpl, .zplii)  - Zebra Programming Language
  - EPL  (.epl, .epl2)   - Eltron Programming Language  
  - PDF  (.pdf)          - Portable Document Format

Environment variables:
  FILE_PRINTER_DEFAULT   - Default printer name
        """,
    )
    
    parser.add_argument(
        "file",
        nargs="?",
        type=Path,
        help="File to print (ZPL, EPL, or PDF)",
    )
    
    parser.add_argument(
        "-p", "--printer",
        dest="printer",
        help="Printer name (uses default if not specified)",
    )
    
    parser.add_argument(
        "-c", "--copies",
        type=int,
        default=1,
        help="Number of copies to print (default: 1)",
    )
    
    parser.add_argument(
        "-t", "--timeout",
        type=int,
        default=30,
        help="Print job timeout in seconds (default: 30)",
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output",
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    
    # Utility commands
    parser.add_argument(
        "--list-printers",
        action="store_true",
        help="List all available printers",
    )
    
    parser.add_argument(
        "--init-config",
        action="store_true",
        help="Create a sample configuration file",
    )
    
    parser.add_argument(
        "--show-config",
        action="store_true",
        help="Show current configuration",
    )
    
    parser.add_argument(
        "--set-default",
        metavar="PRINTER",
        help="Set default printer in config file",
    )
    
    return parser


def cmd_list_printers(verbose: bool = False) -> int:
    """List available printers."""
    try:
        printers = get_available_printers()
        default = get_default_printer()
        
        if not printers:
            print("No printers found.")
            return 1
        
        print("Available printers:")
        for printer in printers:
            marker = " (default)" if printer == default else ""
            print(f"  - {printer}{marker}")
        
        return 0
    except PrinterError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_init_config() -> int:
    """Create sample configuration file."""
    config_path = get_config_paths()[0]  # Local config
    
    if config_path.exists():
        print(f"Config file already exists: {config_path}")
        response = input("Overwrite? [y/N]: ").strip().lower()
        if response != "y":
            print("Aborted.")
            return 1
    
    try:
        with open(config_path, "w", encoding="utf-8") as f:
            f.write(create_sample_config())
        print(f"Created config file: {config_path}")
        return 0
    except OSError as e:
        print(f"Error creating config file: {e}", file=sys.stderr)
        return 1


def cmd_show_config(config: dict) -> int:
    """Show current configuration."""
    print("Current configuration:")
    print(f"  Config file: {config.get('_config_file', 'None (using defaults)')}")
    print(f"  Default printer: {config.get('default_printer', 'Not set')}")
    print(f"  Timeout: {config.get('timeout', 30)} seconds")
    print(f"  Verbose: {config.get('verbose', False)}")
    
    if config.get("printers"):
        print("  Printer aliases:")
        for alias, info in config["printers"].items():
            if isinstance(info, dict):
                print(f"    - {alias}: {info.get('name', 'N/A')}")
            else:
                print(f"    - {alias}: {info}")
    
    return 0


def cmd_set_default(printer_name: str) -> int:
    """Set default printer in config."""
    # Validate printer exists
    if not validate_printer(printer_name):
        printers = get_available_printers()
        print(f"Warning: Printer '{printer_name}' not found in system.", file=sys.stderr)
        print("Available printers:", file=sys.stderr)
        for p in printers:
            print(f"  - {p}", file=sys.stderr)
        
        response = input("Set as default anyway? [y/N]: ").strip().lower()
        if response != "y":
            print("Aborted.")
            return 1
    
    config = load_config()
    config["default_printer"] = printer_name
    
    try:
        path = save_config(config)
        print(f"Default printer set to: {printer_name}")
        print(f"Config saved to: {path}")
        return 0
    except OSError as e:
        print(f"Error saving config: {e}", file=sys.stderr)
        return 1


def resolve_printer(printer_arg: str | None, config: dict) -> str:
    """
    Resolve which printer to use.
    
    Priority:
    1. Command-line argument
    2. Config file default
    3. System default printer
    """
    # Check command-line argument
    if printer_arg:
        # Check if it's an alias
        printers = config.get("printers", {})
        if printer_arg in printers:
            alias_config = printers[printer_arg]
            if isinstance(alias_config, dict):
                return alias_config.get("name", printer_arg)
            return alias_config
        return printer_arg
    
    # Check config default
    config_default = config.get("default_printer")
    if config_default:
        return config_default
    
    # Check system default
    system_default = get_default_printer()
    if system_default:
        return system_default
    
    raise PrinterError(
        "No printer specified. Use -p/--printer, set FILE_PRINTER_DEFAULT "
        "environment variable, or create a config file with default_printer."
    )


def main(args: list[str] | None = None) -> int:
    """Main entry point."""
    parser = create_parser()
    parsed = parser.parse_args(args)
    
    # Load configuration
    config = load_config()
    
    # Apply config defaults to parsed args
    if not parsed.verbose and config.get("verbose"):
        parsed.verbose = True
    if parsed.timeout == 30 and config.get("timeout"):
        parsed.timeout = config.get("timeout")
    
    # Handle utility commands
    if parsed.list_printers:
        return cmd_list_printers(parsed.verbose)
    
    if parsed.init_config:
        return cmd_init_config()
    
    if parsed.show_config:
        return cmd_show_config(config)
    
    if parsed.set_default:
        return cmd_set_default(parsed.set_default)
    
    # Print command requires a file
    if not parsed.file:
        parser.print_help()
        return 1
    
    # Validate file
    file_path = parsed.file.resolve()
    if not file_path.exists():
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        return 1
    
    # Resolve printer
    try:
        printer_name = resolve_printer(parsed.printer, config)
    except PrinterError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    # Validate printer
    if not validate_printer(printer_name):
        print(f"Warning: Printer '{printer_name}' not found in system.", file=sys.stderr)
        if parsed.verbose:
            try:
                printers = get_available_printers()
                print("Available printers:", file=sys.stderr)
                for p in printers:
                    print(f"  - {p}", file=sys.stderr)
            except PrinterError:
                pass
    
    # Detect and validate file type
    file_type = detect_file_type(file_path)
    if file_type == "unknown":
        print(f"Warning: Unknown file type for '{file_path.name}'. Will attempt raw printing.", 
              file=sys.stderr)
    
    # Print the file
    try:
        if parsed.verbose:
            print(f"Printing: {file_path}")
            print(f"File type: {file_type}")
            print(f"Printer: {printer_name}")
            print(f"Copies: {parsed.copies}")
        
        success = print_file(
            file_path=file_path,
            printer_name=printer_name,
            copies=parsed.copies,
            timeout=parsed.timeout,
            verbose=parsed.verbose,
        )
        
        if success:
            print(f"Print job submitted successfully.")
            return 0
        else:
            print("Print job failed.", file=sys.stderr)
            return 1
            
    except PrinterError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
