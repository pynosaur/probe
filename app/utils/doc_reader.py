#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Author: @spacemany2k38
# 2026-12-03

"""Reads the YAML doc file shipped alongside the program."""

import os
from pathlib import Path
from typing import Dict, List, Optional, Union

DocValue = Union[str, List[str]]


def read_app_doc(app_name: str) -> Dict[str, DocValue]:
    """Read the YAML doc for an app, returning a dict of fields."""
    doc_file = _find_doc(app_name)
    if doc_file is None:
        return {}
    return _parse_simple_yaml(doc_file.read_text())


def _find_doc(app_name: str) -> Optional[Path]:
    root = Path(__file__).resolve().parent.parent.parent
    candidates = [
        root / "doc" / f"{app_name}.yaml",
        Path(os.getcwd()) / "doc" / f"{app_name}.yaml",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _unquote(value: str) -> str:
    if len(value) >= 2 and value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    return value


def _parse_simple_yaml(text: str) -> Dict[str, DocValue]:
    """Parse the flat subset of YAML used by doc files.

    Supports `KEY: value`, `KEY: >` folded text, and `KEY:` lists of
    `- "item"` lines. Keys are lowercased.
    """
    result: Dict[str, DocValue] = {}
    key = ""

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if not raw_line[0].isspace():
            name, _, value = stripped.partition(":")
            key = name.strip().lower()
            value = value.strip()
            if value == ">":
                result[key] = ""
            elif value == "":
                result[key] = []
            else:
                result[key] = _unquote(value)
            continue

        current = result.get(key)
        if isinstance(current, list):
            if stripped.startswith("- "):
                current.append(_unquote(stripped[2:].strip()))
        elif isinstance(current, str):
            result[key] = (current + " " + stripped).strip()

    return result


def format_help(app_name: str) -> str:
    """Build the --help text from the doc file."""
    doc = read_app_doc(app_name)
    lines = [f"{app_name} - {doc.get('description', '')}".rstrip(" -")]
    for section in ("usage", "options", "examples"):
        items = doc.get(section, [])
        if items:
            lines.append("")
            lines.append(f"{section.upper()}:")
            lines.extend(f"    {item}" for item in items)
    return "\n".join(lines)
