#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Author: @spacemany2k38
# 2026-12-03

"""TCP connect checks: is a port open, closed, or filtered?"""

import socket
import time
from typing import List, Tuple

MAX_PORT = 65535


def parse_ports(spec: str) -> List[int]:
    """Expand "22,80,8000-8010" into a sorted list of unique ports."""
    ports = set()
    for part in spec.split(","):
        low, dash, high = part.strip().partition("-")
        try:
            start = int(low)
            end = int(high) if dash else start
        except ValueError:
            raise ValueError(f"'{part}' is not a port or a range") from None
        if not 1 <= start <= end <= MAX_PORT:
            raise ValueError(
                f"'{part}' is outside the valid port range 1-{MAX_PORT}"
            )
        ports.update(range(start, end + 1))
    return sorted(ports)


def check(host: str, port: int, timeout: float = 1.0) -> Tuple[str, float]:
    """Try one TCP handshake. Return (state, elapsed milliseconds).

    States: open (handshake completed), closed (connection refused),
    filtered (no answer before the timeout), unreachable (no route).
    """
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            state = "open"
    except socket.timeout:
        state = "filtered"
    except ConnectionRefusedError:
        state = "closed"
    except OSError:
        state = "unreachable"
    return state, (time.perf_counter() - started) * 1000
