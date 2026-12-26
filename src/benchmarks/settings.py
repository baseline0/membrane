"""Typed environment settings for benchmarks."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Runtime configuration loaded from the process environment."""

    bench_out_dir: Path = Path(".")


def load_settings() -> Settings:
    """Load current settings from the environment."""
    return Settings(
        bench_out_dir=Path(os.environ.get("BENCH_OUT_DIR", ".")),
    )
