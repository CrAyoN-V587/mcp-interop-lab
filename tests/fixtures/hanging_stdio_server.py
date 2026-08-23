"""Start successfully but never answer, for timeout cleanup tests."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

Path(sys.argv[1]).write_text(str(os.getpid()), encoding="utf-8")
time.sleep(60)
