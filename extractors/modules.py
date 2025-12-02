"""
Module extractor for WinDbg/cdb output.

Parses the output of commands like:
    lmtn

Typical format (simplified):

start             end                 module name
fffff800`02a0a000 fffff800`02ab3000   nt       (pdb symbols)  ...
...

We extract:
- start
- end
- module_name
- path (best-effort, last token that looks like a path or file)
- raw_line
"""

from __future__ import annotations

import re
from typing import Dict, List, Any


# Example line regex:
# start_address end_address module_name rest...
_MODULE_LINE_RE = re.compile(
    r"^([0-9a-fA-F`]+)\s+([0-9a-fA-F`]+)\s+(\S+)\s+(.*)$"
)


class ModuleExtractor:
    @staticmethod
    def parse(output: str) -> List[Dict[str, Any]]:
        """
        Parse module information from WinDbg output.

        :param output: Raw text from 'lmtn' or similar.
        :return: List of module dictionaries.
        """
        lines = output.splitlines()
        modules: List[Dict[str, Any]] = []

        header_found = False

        for line in lines:
            stripped = line.strip()
            # Look for header line once
            if not header_found:
                # A heuristic: the header line typically contains 'start' and 'module name'
                if "start" in stripped.lower() and "module name" in stripped.lower():
                    header_found = True
                continue

            if not stripped:
                continue

            m = _MODULE_LINE_RE.match(stripped)
            if not m:
                # Some lines may not match the simplified pattern; skip them.
                continue

            start_addr, end_addr, module_name, rest = m.groups()

            path = ModuleExtractor._extract_path_candidate(rest)

            modules.append(
                {
                    "start": start_addr,
                    "end": end_addr,
                    "module_name": module_name,
                    "path": path,
                    "raw_line": stripped,
                }
            )

        return modules

    @staticmethod
    def _extract_path_candidate(rest: str) -> str:
        """
        Best-effort extraction of a file path or filename from the 'rest' of the line.
        """
        # Many outputs have something like:
        # (pdb symbols)  c:\symbols\ntkrnlmp.pdb\...
        # or full path to the module.
        tokens = rest.split()
        if not tokens:
            return ""

        # First try last token that looks like a path/file
        for tok in reversed(tokens):
            lower = tok.lower()
            if (
                "\\" in tok
                or ":" in tok
                or lower.endswith(".sys")
                or lower.endswith(".exe")
                or lower.endswith(".dll")
            ):
                return tok

        # Fallback: just return the last token
        return tokens[-1]
