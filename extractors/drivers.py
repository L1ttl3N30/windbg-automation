"""
Driver extractor for WinDbg/cdb output.

This uses module information (from ModuleExtractor) and classifies
kernel-mode drivers based on filename heuristics.

We consider a module a "driver" if its module_name or path ends with '.sys'
(case-insensitive).
"""

from __future__ import annotations

from typing import Dict, List, Any


class DriverExtractor:
    @staticmethod
    def from_modules(modules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filter out modules that look like drivers (.sys).

        :param modules: List of module dictionaries (from ModuleExtractor).
        :return: List of driver dictionaries (subset of modules).
        """
        drivers: List[Dict[str, Any]] = []

        for mod in modules:
            name = (mod.get("module_name") or "").lower()
            path = (mod.get("path") or "").lower()

            if name.endswith(".sys") or path.endswith(".sys"):
                drivers.append(mod)

        return drivers
