from vodreview.video.sync import Sync


def test_constant_offset():
    sync = Sync.from_readings([(0, 12), (30, 42), (60, 72)])  # clock 12 s ahead of the video
    assert sync.to_video(711.5) == 699


def test_pause_shifts_offset():
    # a 20 s pause at video 40 s: the clock stops, the video keeps going
    sync = Sync.from_readings([(0, 12), (30, 42), (60, 52), (90, 82)])
    assert sync.to_video(42.5) == 30   # before the pause: offset +12
    assert sync.to_video(82.5) == 90   # after the pause: offset -8


def test_misread_is_dropped():
    sync = Sync.from_readings([(0, 12), (30, 402), (60, 72)])  # 00:42 misread as 06:42
    assert len(sync.samples) == 2


def test_to_game_reverses_to_video():
    sync = Sync.from_readings([(0, 12), (30, 42), (60, 52), (90, 82)])  # the same 20 s pause
    assert sync.to_game(30) == 42.5
    assert sync.to_game(90) == 82.5
    assert sync.to_game(sync.to_video(700)) == 700
