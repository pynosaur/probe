#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Author: @spacemany2k38
# 2026-12-03

import sys
from pathlib import Path

if __name__ == "__main__" and __package__ is None:
    sys.path.append(str(Path(__file__).resolve().parent.parent))
    __package__ = "app"

from app import __version__
import socket

from app.core.scanner import check, parse_ports
from app.utils.doc_reader import format_help, read_app_doc

NAME = "probe"
EXIT_ERROR = 2


def print_help() -> None:
    print(format_help(NAME))


def print_version() -> None:
    print(read_app_doc(NAME).get("version", __version__))


def _die(message: str) -> None:
    print(f"{NAME}: {message}", file=sys.stderr)
    sys.exit(EXIT_ERROR)


def main() -> int:
    args = sys.argv[1:]

    if not args or args[0] in ("-h", "--help", "help"):
        print_help()
        return 0

    if args[0] in ("-v", "--version"):
        print_version()
        return 0

    timeout = 1.0
    words = []
    index = 0
    while index < len(args):
        arg = args[index]
        if arg == "-t":
            index += 1
            if index >= len(args):
                _die("-t requires seconds")
            try:
                timeout = float(args[index])
            except ValueError:
                timeout = 0.0
            if timeout <= 0:
                _die(f"-t needs a positive number, got: {args[index]}")
        elif arg.startswith("-"):
            _die(f"unknown option: {arg}")
        else:
            words.append(arg)
        index += 1

    if len(words) < 2:
        _die("expected a host and at least one port")

    host = words[0]
    try:
        ports = parse_ports(",".join(words[1:]))
        socket.getaddrinfo(host, None)
    except ValueError as error:
        _die(str(error))
    except socket.gaierror:
        _die(f"cannot resolve '{host}'")

    all_open = True
    try:
        for port in ports:
            state, elapsed = check(host, port, timeout)
            all_open = all_open and state == "open"
            print(f"{port:>5}/tcp  {state:<11}  {elapsed:7.1f} ms")
    except KeyboardInterrupt:
        return 130
    return 0 if all_open else 1


if __name__ == "__main__":
    sys.exit(main())
