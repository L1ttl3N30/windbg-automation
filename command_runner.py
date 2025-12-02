"""
High-level command runner for WinDbg/cdb.

This module uses DebuggerBridge to:
- Run process, module, and driver-related commands.
- Parse the output using extractor modules.
- Save the results to JSON.

CLI usage example (from project root):

    python command_runner.py ^
        --debugger "C:\\Program Files (x86)\\Windows Kits\\10\\Debuggers\\x64\\cdb.exe" ^
        --dump "C:\\dumps\\memory.dmp" ^
        --output results.json

By default it gathers:
- processes (via '!process 0 1')
- modules (via 'lmtn')
- drivers (derived from modules)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List

from debugger_bridge import DebuggerBridge
from extractors import ProcessExtractor, ModuleExtractor, DriverExtractor


class KernelCommandRunner:
    """
    High-level interface for running standard kernel-analysis commands.
    """

    def __init__(self, debugger_path: str, dump_path: str) -> None:
        self.bridge = DebuggerBridge(debugger_path=debugger_path, dump_path=dump_path)

    def get_processes(self) -> List[Dict[str, Any]]:
        output = self.bridge.run_command("!process 0 1")
        return ProcessExtractor.parse(output)

    def get_modules(self) -> List[Dict[str, Any]]:
        output = self.bridge.run_command("lmtn")
        return ModuleExtractor.parse(output)

    def get_drivers(self, modules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return DriverExtractor.from_modules(modules)

    def collect_all(self) -> Dict[str, Any]:
        """
        Collect processes, modules, and drivers into a single structure.
        """
        processes = self.get_processes()
        modules = self.get_modules()
        drivers = self.get_drivers(modules)

        return {
            "processes": processes,
            "modules": modules,
            "drivers": drivers,
        }

    @staticmethod
    def save_json(data: Dict[str, Any], path: str) -> None:
        """
        Save structured data to a JSON file.
        """
        out_path = Path(path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="WinDbg/cdb offline kernel analysis wrapper."
    )
    parser.add_argument(
        "--debugger",
        required=True,
        help="Path to cdb.exe / kd.exe / WinDbg CLI (e.g. cdb.exe).",
    )
    parser.add_argument(
        "--dump",
        required=True,
        help="Path to Windows crash dump or kernel memory dump.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to JSON output file (e.g. analysis.json).",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    runner = KernelCommandRunner(debugger_path=args.debugger, dump_path=args.dump)

    data = runner.collect_all()
    runner.save_json(data, args.output)


if __name__ == "__main__":
    main()
