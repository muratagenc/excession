# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
"""Standalone binaries have no .py sources: the compile-cache fingerprint must still work (0.1.1 release fix)."""
import unittest
from pathlib import Path
from unittest import mock

from excession import compcache


class FrozenFingerprint(unittest.TestCase):
    def test_missing_sources_fall_back_to_executable(self):
        compcache.compiler_fingerprint.cache_clear()
        try:
            with mock.patch.object(Path, "read_bytes", side_effect=FileNotFoundError("no .py in a binary")):
                fp = compcache.compiler_fingerprint()
            self.assertEqual(len(fp), 64)
        finally:
            compcache.compiler_fingerprint.cache_clear()


if __name__ == "__main__":
    unittest.main()
