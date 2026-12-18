import unittest
from unittest.mock import patch
from scripts.check_ports import assess, main

RUNNING = "true|bridge|"
LOCAL = "5678/tcp -> 127.0.0.1:5678"


class CheckPorts(unittest.TestCase):
    def test_local_editor(self):
        self.assertEqual(assess("editor", RUNNING, LOCAL)[0], "PASS")

    def test_ipv6_local(self):
        self.assertEqual(assess("editor", RUNNING, "5678/tcp -> [::1]:5678")[0], "PASS")

    def test_wildcard_after_valid_mapping(self):
        for addr in ("0.0.0.0", "[::]", "192.0.2.3"):
            extra = f"\n5678/tcp -> {addr}:7777"
            self.assertEqual(assess("editor", RUNNING, LOCAL + extra)[0], "FAIL")

    def test_unexpected_service(self):
        self.assertEqual(assess("editor", RUNNING, "8000/tcp -> 127.0.0.1:8000")[0], "FAIL")

    def test_memory_policy(self):
        self.assertEqual(assess("memory", RUNNING, "")[0], "PASS")
        self.assertEqual(assess("memory", RUNNING, "5432/tcp -> 127.0.0.1:5432")[0], "FAIL")

    def test_unconfirmed(self):
        for state in ("false|bridge|", "true|bridge|podid", "true|container:abc|", ""):
            self.assertEqual(assess("memory", state, "")[0], "REVIEW")
        self.assertEqual(assess("editor", RUNNING, "unexpected")[0], "REVIEW")
        self.assertEqual(assess("editor", RUNNING, "")[0], "REVIEW")

    def test_host_network(self):
        self.assertEqual(assess("memory", "true|host|", "")[0], "FAIL")

    @patch("sys.argv", ["check_ports.py", "--editor", "app", "--memory", "db"])
    @patch("scripts.check_ports.podman", side_effect=FileNotFoundError)
    @patch("builtins.print")
    def test_missing_runtime(self, output, command):
        self.assertEqual(main(), 2)
        self.assertEqual(output.call_count, 2)
