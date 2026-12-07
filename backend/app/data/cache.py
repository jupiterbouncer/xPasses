"""Local file-system cache utilities for JSON metadata and Parquet pass tables."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any, Optional

import pandas as pd


def ensure_dir(path: Path) -> Path:
    """Create a directory and any missing parent directories."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_json(path: Path) -> Optional[Any]:
    """Read JSON data from disk if the file exists, else return None."""
    if not path.exists():
        return None
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, payload: Any) -> None:
    """Atomically write JSON data to disk using a temporary file."""
    ensure_dir(path.parent)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def read_parquet(path: Path) -> Optional[pd.DataFrame]:
    """Read a cached Parquet file into a pandas DataFrame, or return None."""
    if not path.exists():
        return None
    return pd.read_parquet(path)


def write_parquet(path: Path, df: pd.DataFrame) -> None:
    """Atomically write a pandas DataFrame to a Parquet file."""
    ensure_dir(path.parent)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".parquet.tmp")
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        df.to_parquet(tmp_path, index=False)
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
