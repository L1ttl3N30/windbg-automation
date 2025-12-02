"""
Process extractor for WinDbg/cdb output.

Parses the output of a command like:
    !process 0 1

We look for blocks that start with a line similar to:

    PROCESS fffffa8001f5bb30  SessionId: 1  Cid: 020c    Peb: 7fffffd4000  ParentCid: 01f0
        ...
        Image: notepad.exe

We extract:
- process_address
- session_id
- cid (raw string, usually "PID")
- parent_cid
- image (process name)
- raw_block (original text for that process, useful for debugging)
"""

from __future__ import annotations

import re
from typing import Dict, List, Any


_PROCESS_HEADER_RE = re.compile(
    r"^PROCESS\s+([0-9a-fA-F`]+)\s+SessionId:\s+(\S+)\s+Cid:\s+([0-9a-fA-F]+).*?(ParentCid:\s*([0-9a-fA-F]+))?",
    re.IGNORECASE,
)


class ProcessExtractor:
    @staticmethod
    def parse(output: str) -> List[Dict[str, Any]]:
        """
        Parse process information from WinDbg output.

        :param output: Raw text from '!process 0 1' or similar.
        :return: List of process dictionaries.
        """
        lines = output.splitlines()
        processes: List[Dict[str, Any]] = []

        current_lines: List[str] = []
        current_proc: Dict[str, Any] = {}

        def flush_current() -> None:
            nonlocal current_proc, current_lines
            if current_proc:
                current_proc["raw_block"] = "\n".join(current_lines).strip()
                processes.append(current_proc)
            current_proc = {}
            current_lines = []

        for line in lines:
            header_match = _PROCESS_HEADER_RE.match(line.strip())
            if header_match:
                # Start of a new process block
                flush_current()
                addr = header_match.group(1)
                session_id = header_match.group(2)
                cid = header_match.group(3)
                parent_cid = header_match.group(5) or ""

                current_proc = {
                    "process_address": addr,
                    "session_id": session_id,
                    "cid": cid,
                    "parent_cid": parent_cid,
                    "image": "",  # will fill later
                }
                current_lines.append(line)
            else:
                if current_proc:
                    current_lines.append(line)
                    stripped = line.strip()
                    # Look for "Image: something.exe"
                    if stripped.lower().startswith("image:"):
                        # Image: notepad.exe
                        _, _, img = stripped.partition(":")
                        current_proc["image"] = img.strip()

        # Flush last one
        flush_current()
        return processes
