# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
import os

# D-051: the suite never reads or writes the user's compile cache (subprocesses inherit this);
# tests/test_compcache.py turns it on explicitly with a temporary folder.
os.environ["EXCESSION_CACHE"] = "off"
