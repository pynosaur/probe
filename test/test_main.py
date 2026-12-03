#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Author: @spacemany2k38
# 2026-12-03

import socket
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.scanner import check, parse_ports


class TestParsePorts(unittest.TestCase):

    def test_single_port(self):
        self.assertEqual(parse_ports("80"), [80])

    def test_list_and_range(self):
        self.assertEqual(parse_ports("443,22,8000-8002"), [22, 443, 8000, 8001, 8002])

    def test_duplicates_collapse(self):
        self.assertEqual(parse_ports("80,80,79-81"), [79, 80, 81])

    def test_limits(self):
        self.assertEqual(parse_ports("1,65535"), [1, 65535])

    def test_invalid_specs(self):
        for spec in ("0", "65536", "http", "90-80", "", "1-", "-5"):
            with self.assertRaises(ValueError, msg=spec):
                parse_ports(spec)


class TestCheck(unittest.TestCase):

    def test_listening_port_is_open(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            server.listen(1)
            port = server.getsockname()[1]
            state, elapsed = check("127.0.0.1", port, timeout=2.0)
        self.assertEqual(state, "open")
        self.assertGreaterEqual(elapsed, 0.0)

    def test_released_port_is_closed(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            port = server.getsockname()[1]
        state, _ = check("127.0.0.1", port, timeout=2.0)
        self.assertEqual(state, "closed")


if __name__ == "__main__":
    unittest.main()
