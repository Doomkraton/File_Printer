"""
Printer utilities for cross-platform printing.

Handles printer discovery and raw printing on Windows and Linux.
Supports ZPL, EPL (raw label formats) and PDF files.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Optional


class PrinterError(Exception):
    """Exception raised for printer-related errors."""
    pass


def get_available_printers() -> list[str]:
    """
    Get list of available printers on the system.
    
    Returns:
        list[str]: List of printer names.
    
    Raises:
        PrinterError: If unable to enumerate printers.
    """
    if sys.platform == "win32":
        return _get_windows_printers()
    else:
        return _get_linux_printers()


def _get_windows_printers() -> list[str]:
    """Get printers on Windows using PowerShell."""
    try:
        result = subprocess.run(
            ["powershell", "-Command", "Get-Printer | Select-Object -ExpandProperty Name"],
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        printers = [p.strip() for p in result.stdout.strip().split("\n") if p.strip()]
        return printers
    except subprocess.TimeoutExpired:
        raise PrinterError("Timeout while enumerating printers")
    except subprocess.CalledProcessError as e:
        raise PrinterError(f"Failed to enumerate printers: {e.stderr}")
    except FileNotFoundError:
        raise PrinterError("PowerShell not found. Ensure you're running on Windows.")


def _get_linux_printers() -> list[str]:
    """Get printers on Linux using lpstat."""
    try:
        result = subprocess.run(
            ["lpstat", "-a"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            # Try alternative method
            result = subprocess.run(
                ["lpstat", "-p"],
                capture_output=True,
                text=True,
                timeout=30,
            )
        
        printers = []
        for line in result.stdout.strip().split("\n"):
            if line.strip():
                # lpstat -a format: "printer_name accepting requests..."
                # lpstat -p format: "printer printer_name is idle..."
                parts = line.split()
                if parts:
                    if parts[0] == "printer":
                        printers.append(parts[1])
                    else:
                        printers.append(parts[0])
        return printers
    except subprocess.TimeoutExpired:
        raise PrinterError("Timeout while enumerating printers")
    except FileNotFoundError:
        raise PrinterError("CUPS not installed. Install cups package.")


def get_default_printer() -> Optional[str]:
    """
    Get the system default printer.
    
    Returns:
        Optional[str]: Default printer name or None.
    """
    if sys.platform == "win32":
        try:
            result = subprocess.run(
                ["powershell", "-Command", 
                 "(Get-WmiObject -Query \"SELECT * FROM Win32_Printer WHERE Default=$true\").Name"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
    else:
        try:
            result = subprocess.run(
                ["lpstat", "-d"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode == 0:
                # Format: "system default destination: printer_name"
                output = result.stdout.strip()
                if ":" in output:
                    return output.split(":")[-1].strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
    
    return None


def detect_file_type(file_path: Path) -> str:
    """
    Detect the type of print file.
    
    Args:
        file_path: Path to the file.
    
    Returns:
        str: One of 'zpl', 'epl', 'pdf', or 'unknown'.
    """
    suffix = file_path.suffix.lower()
    
    if suffix == ".pdf":
        return "pdf"
    elif suffix in (".zpl", ".zplii"):
        return "zpl"
    elif suffix in (".epl", ".epl2"):
        return "epl"
    
    # Try to detect by content
    try:
        with open(file_path, "rb") as f:
            header = f.read(1024)
            
            # PDF magic number
            if header.startswith(b"%PDF"):
                return "pdf"
            
            # ZPL typically starts with ^XA
            if b"^XA" in header or b"~" in header[:10]:
                return "zpl"
            
            # EPL typically starts with N (new label) or other EPL commands
            if header.startswith(b"N\n") or header.startswith(b"N\r"):
                return "epl"
    except OSError:
        pass
    
    return "unknown"


def print_file(
    file_path: Path,
    printer_name: str,
    copies: int = 1,
    timeout: int = 30,
    verbose: bool = False,
) -> bool:
    """
    Print a file to the specified printer.
    
    Args:
        file_path: Path to the file to print.
        printer_name: Name of the printer.
        copies: Number of copies to print.
        timeout: Timeout in seconds.
        verbose: Print verbose output.
    
    Returns:
        bool: True if print job was submitted successfully.
    
    Raises:
        PrinterError: If printing fails.
        FileNotFoundError: If the file doesn't exist.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    file_type = detect_file_type(file_path)
    
    if verbose:
        print(f"Detected file type: {file_type}")
        print(f"Printing to: {printer_name}")
        print(f"Copies: {copies}")
    
    if sys.platform == "win32":
        return _print_windows(file_path, printer_name, file_type, copies, timeout, verbose)
    else:
        return _print_linux(file_path, printer_name, file_type, copies, timeout, verbose)


def _print_windows(
    file_path: Path,
    printer_name: str,
    file_type: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Print file on Windows."""
    
    if file_type in ("zpl", "epl", "unknown"):
        # Raw printing for label formats
        return _print_raw_windows(file_path, printer_name, copies, timeout, verbose)
    elif file_type == "pdf":
        return _print_pdf_windows(file_path, printer_name, copies, timeout, verbose)
    else:
        raise PrinterError(f"Unsupported file type: {file_type}")


def _print_raw_windows(
    file_path: Path,
    printer_name: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Send raw data to printer on Windows."""
    
    # Use PowerShell to send raw data
    ps_script = f'''
$printerName = "{printer_name}"
$filePath = "{file_path}"
$copies = {copies}

for ($i = 0; $i -lt $copies; $i++) {{
    $content = [System.IO.File]::ReadAllBytes($filePath)
    
    $printerPath = "\\\\localhost\\$printerName"
    
    Add-Type -AssemblyName System.Drawing
    $doc = New-Object System.Drawing.Printing.PrintDocument
    $doc.PrinterSettings.PrinterName = $printerName
    
    # Use raw printing via filesystem
    $tempPath = [System.IO.Path]::GetTempFileName()
    Copy-Item -Path $filePath -Destination $tempPath
    
    # Send to printer using copy command
    cmd /c copy /b "$tempPath" "\\\\localhost\\$printerName" 2>&1
    
    Remove-Item $tempPath -Force -ErrorAction SilentlyContinue
}}
Write-Host "OK"
'''
    
    # Alternative: use COPY command for raw printing
    try:
        for _ in range(copies):
            # Escape backslashes in printer name for cmd
            cmd = f'copy /b "{file_path}" "\\\\localhost\\{printer_name}"'
            result = subprocess.run(
                ["cmd", "/c", cmd],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            if verbose:
                if result.stdout:
                    print(result.stdout)
                if result.stderr:
                    print(result.stderr, file=sys.stderr)
        return True
    except subprocess.TimeoutExpired:
        raise PrinterError(f"Print job timed out after {timeout} seconds")
    except Exception as e:
        raise PrinterError(f"Failed to print: {e}")


def _print_pdf_windows(
    file_path: Path,
    printer_name: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Print PDF on Windows using SumatraPDF or Adobe Reader."""
    
    # Try SumatraPDF first (commonly used for silent printing)
    sumatra_paths = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "SumatraPDF" / "SumatraPDF.exe",
        Path(os.environ.get("PROGRAMFILES", "")) / "SumatraPDF" / "SumatraPDF.exe",
        Path(os.environ.get("PROGRAMFILES(X86)", "")) / "SumatraPDF" / "SumatraPDF.exe",
    ]
    
    sumatra_exe = None
    for path in sumatra_paths:
        if path.exists():
            sumatra_exe = path
            break
    
    # Also check if it's in PATH
    if not sumatra_exe:
        sumatra_exe = shutil.which("SumatraPDF.exe") or shutil.which("SumatraPDF")
    
    if sumatra_exe:
        try:
            cmd = [
                str(sumatra_exe),
                "-print-to", printer_name,
                "-print-settings", f"{copies}x",
                "-silent",
                str(file_path),
            ]
            if verbose:
                print(f"Using SumatraPDF: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            return True
        except subprocess.TimeoutExpired:
            raise PrinterError(f"PDF print job timed out after {timeout} seconds")
    
    # Fallback to PowerShell Start-Process with default PDF handler
    try:
        ps_cmd = f'Start-Process -FilePath "{file_path}" -Verb PrintTo -ArgumentList "{printer_name}" -Wait'
        for _ in range(copies):
            result = subprocess.run(
                ["powershell", "-Command", ps_cmd],
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        return True
    except subprocess.TimeoutExpired:
        raise PrinterError(f"PDF print job timed out after {timeout} seconds")
    except Exception as e:
        raise PrinterError(f"Failed to print PDF. Install SumatraPDF for best results. Error: {e}")


def _print_linux(
    file_path: Path,
    printer_name: str,
    file_type: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Print file on Linux using CUPS."""
    
    if file_type in ("zpl", "epl", "unknown"):
        return _print_raw_linux(file_path, printer_name, copies, timeout, verbose)
    elif file_type == "pdf":
        return _print_pdf_linux(file_path, printer_name, copies, timeout, verbose)
    else:
        raise PrinterError(f"Unsupported file type: {file_type}")


def _print_raw_linux(
    file_path: Path,
    printer_name: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Send raw data to printer on Linux using lpr with raw option."""
    try:
        cmd = [
            "lpr",
            "-P", printer_name,
            "-#", str(copies),
            "-o", "raw",  # Send raw data without processing
            str(file_path),
        ]
        
        if verbose:
            print(f"Command: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        
        if result.returncode != 0:
            raise PrinterError(f"lpr failed: {result.stderr}")
        
        if verbose and result.stdout:
            print(result.stdout)
        
        return True
    except subprocess.TimeoutExpired:
        raise PrinterError(f"Print job timed out after {timeout} seconds")
    except FileNotFoundError:
        raise PrinterError("lpr command not found. Install CUPS: sudo apt install cups")


def _print_pdf_linux(
    file_path: Path,
    printer_name: str,
    copies: int,
    timeout: int,
    verbose: bool,
) -> bool:
    """Print PDF on Linux using lpr."""
    try:
        cmd = [
            "lpr",
            "-P", printer_name,
            "-#", str(copies),
            str(file_path),
        ]
        
        if verbose:
            print(f"Command: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        
        if result.returncode != 0:
            raise PrinterError(f"lpr failed: {result.stderr}")
        
        if verbose and result.stdout:
            print(result.stdout)
        
        return True
    except subprocess.TimeoutExpired:
        raise PrinterError(f"Print job timed out after {timeout} seconds")
    except FileNotFoundError:
        raise PrinterError("lpr command not found. Install CUPS: sudo apt install cups")


def validate_printer(printer_name: str) -> bool:
    """
    Check if a printer exists on the system.
    
    Args:
        printer_name: Name of the printer to validate.
    
    Returns:
        bool: True if printer exists.
    """
    try:
        printers = get_available_printers()
        return printer_name in printers
    except PrinterError:
        return False
