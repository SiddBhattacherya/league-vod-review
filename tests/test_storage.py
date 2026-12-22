import pytest

from vodreview import storage
from vodreview.settings import settings


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    """Point DATA_DIR at an empty temporary folder (an environment variable wins over .env)."""
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    settings.cache_clear()  # settings are read once: read them again with the new DATA_DIR
    yield tmp_path
    settings.cache_clear()  # and back to the real ones for the other tests


def test_save_then_load(data_dir):
    report = {"match_id": "NA1_1", "video": "C:/vods/game.mp4", "deaths": []}
    path = storage.save_report("NA1_1", report)
    assert path == data_dir / "reports" / "NA1_1.json"
    assert storage.load_report("NA1_1") == report
    assert storage.has_report("NA1_1")
    assert storage.list_reports() == ["NA1_1"]
    assert storage.video_path("NA1_1").name == "game.mp4"


def test_missing_report():
    assert not storage.has_report("NA1_2")
    assert storage.list_reports() == []
    with pytest.raises(FileNotFoundError):
        storage.load_report("NA1_2")


@pytest.mark.parametrize("bad", ["../.env", "NA1_1/../../x", "na1_1", "NA1_", ""])
def test_refuses_anything_but_a_match_id(bad):
    with pytest.raises(ValueError):
        storage.load_report(bad)
