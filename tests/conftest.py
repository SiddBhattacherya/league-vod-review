"""Shared test fixtures: pytest finds this file by name and makes these available to every test."""
import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures" / "riot"


@pytest.fixture(scope="module")
def game2():
    """(match, timeline) for game 2, anonymised and trimmed by scripts/make_riot_fixture.py."""
    load = lambda kind: json.loads((FIXTURES / f"NA1_5690104142_{kind}.json").read_text())
    return load("match"), load("timeline")
