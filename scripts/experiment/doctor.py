#!/usr/bin/env python3
"""Validate the VPS before the autonomous week starts."""

from __future__ import annotations

import sys

from autopilot import check

if __name__ == "__main__":
    sys.exit(check())
