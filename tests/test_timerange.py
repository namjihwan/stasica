from pycapcut import Timerange


def test_from_seconds_converts_to_microseconds():
    tr = Timerange.from_seconds(1.5, 2.25)
    assert tr.start == 1_500_000
    assert tr.duration == 2_250_000


def test_end_and_seconds_properties():
    tr = Timerange(start=1_000_000, duration=500_000)
    assert tr.end == 1_500_000
    assert tr.start_seconds == 1.0
    assert tr.duration_seconds == 0.5


def test_dict_round_trip():
    tr = Timerange(start=100, duration=200)
    assert Timerange.from_dict(tr.to_dict()) == tr
