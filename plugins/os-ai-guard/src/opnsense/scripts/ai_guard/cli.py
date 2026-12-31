#!/usr/local/bin/python3

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ai_guard.cli import main

raise SystemExit(main())
