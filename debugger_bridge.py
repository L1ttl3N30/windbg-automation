"""
Debugger bridge for WinDbg/cdb.

This module provides a simple wrapper around WinDbg/cdb that:
- Launches the debugger as a subprocess.
- Runs a specified command (or sequence) against a dump file.
- Returns the combined stdout/stderr as text.

Design:
- One-shot subprocess per command (simpler and safer than maintaining an
  interactive session, and still fully programmatic).
- Intended for offline analysis of crash dumps or kernel memory dumps.

Usage example:
    from debugger_bridge import DebuggerBridge

    bridge = DebuggerBridge(debugger_path="cdb.exe", dump_path="C:\\path\\mem.dmp")
    output = bridge.run_command("!process 0 1")
"""

from __future__ import annotations

import subprocess
import shutil
from pathlib import Path
from typing import List, Optional


class DebuggerBridge:
    """
    A simple wrapper around WinDbg/cdb for offline dump analysis.

    This implementation uses one-shot debugger invocations:
    for each command, we start the debugger with:
        <debugger> -z <dump> -c "<command>; qd"

    This avoids the complexity of maintaining an interactive session while
    still allowing programmatic usage.
    """

    def __init__(
        self,
        debugger_path: str = "cdb.exe",
        dump_path: Optional[str] = None,
        extra_args: Optional[List[str]] = None,
    ) -> None:
        """
        :param debugger_path: Path to cdb.exe, kd.exe, or WinDbg CLI.
        :param dump_path: Path to the crash dump / memory dump file.
        :param extra_args: Additional arguments passed to debugger.
        """
        self.debugger_path = debugger_path
        self.dump_path = Path(dump_path) if dump_path is not None else None
        self.extra_args = extra_args or []

        resolved = shutil.which(self.debugger_path) or self.debugger_path
        self._check_debugger_exists(resolved)
        self.debugger_path = resolved

        if self.dump_path is not None and not self.dump_path.exists():
            raise FileNotFoundError(f"Dump file not found: {self.dump_path}")

    @staticmethod
    def _check_debugger_exists(path: str) -> None:
        exe = Path(path)
        if not exe.exists():
            raise FileNotFoundError(
                f"Debugger executable not found: {path}. "
                "Make sure WinDbg/cdb is installed and available."
            )

    def _build_base_args(self) -> List[str]:
        args: List[str] = [self.debugger_path]
        if self.dump_path is not None:
            args.extend(["-z", str(self.dump_path)])
        args.extend(self.extra_args)
        return args

    def run_command(self, command: str, timeout: int = 120) -> str:
        """
        Run a single debugger command against the dump and return raw output.

        :param command: Debugger command(s), e.g. '!process 0 1'
        :param timeout: Timeout in seconds for the debugger process.
        :return: Combined stdout + stderr as text.
        """
        # Ensure we quit the debugger after running the command.
        full_cmd = f"{command}; qd"

        args = self._build_base_args()
        args.extend(["-c", full_cmd])

        proc = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout,
            errors="replace",
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        return output
