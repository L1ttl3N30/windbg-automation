# WinDbg / cdb Python Wrapper for Offline Kernel Analysis

This project provides a **minimal, defensive-only** Python wrapper around
**WinDbg / cdb / kd** for **offline Windows kernel analysis**.

It is intended for:
- Blue-team analysts
- Incident responders
- Malware analysts working on isolated lab VMs and crash dumps

It **does not** provide any offensive or exploitation capabilities.

---

## Features

- Launches WinDbg / cdb / kd as a subprocess.
- Runs debugger commands programmatically (one-shot per command).
- Parses output for:
  - Processes (`!process 0 1`)
  - Modules (`lmtn`)
  - Drivers (modules identified as `.sys`).
- Saves structured results to JSON for further analysis.

---

## Project Structure

```text
.
├── debugger_bridge.py      # Wrapper around WinDbg/cdb subprocess
├── command_runner.py       # High-level runner + CLI
├── extractors
│   ├── __init__.py
│   ├── processes.py        # Parses '!process 0 1' output
│   ├── modules.py          # Parses 'lmtn' output
│   └── drivers.py          # Extracts drivers from modules
└── README.md


# requirements
1. python 3.8+
2. windows with:
    cdb.exe,kd.exe or WinDbug CLI installed
    (debug tools are usually installed with Windows SDK)

# usage
1. C:\dumps\memory.dmp
2. identify debugger path. commons are:
C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe
C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\kd.exe
3. run from project root:
python command_runner.py ^
  --debugger "C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe" ^
  --dump "C:\dumps\memory.dmp" ^
  --output "analysis.json"
