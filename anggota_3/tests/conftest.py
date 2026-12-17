"""Fixture dan konfigurasi pytest untuk aplikasi Anggota 3."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from core.data_loader import (  # noqa: E402
    load_error_analysis,
    load_history_data,
    load_history_repository,
    load_metadata,
    load_metrics,
    load_pipeline,
)


@pytest.fixture(scope="session")
def metadata() -> dict:
    return load_metadata()


@pytest.fixture(scope="session")
def pipeline():
    return load_pipeline()


@pytest.fixture(scope="session")
def history_repository():
    return load_history_repository()


@pytest.fixture(scope="session")
def history_data():
    return load_history_data()


@pytest.fixture(scope="session")
def metrics():
    return load_metrics()


@pytest.fixture(scope="session")
def error_analysis():
    return load_error_analysis()
