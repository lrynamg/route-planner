from history import format_history, load_trips, save_trip


def test_trip_saved_and_loaded(tmp_path):
    f = tmp_path / "history.json"
    save_trip(f, {"start": "A", "end": "B", "distance_km": 12.5})
    trips = load_trips(f)
    assert len(trips) == 1
    assert trips[0]["end"] == "B"


def test_multiple_trips_are_kept_in_order(tmp_path):
    f = tmp_path / "history.json"
    save_trip(f, {"start": "A", "end": "B"})
    save_trip(f, {"start": "C", "end": "D"})
    assert [t["start"] for t in load_trips(f)] == ["A", "C"]


def test_missing_file_returns_empty_list(tmp_path):
    assert load_trips(tmp_path / "none.json") == []


def test_damaged_file_returns_empty_list(tmp_path):
    f = tmp_path / "history.json"
    f.write_text("this is not json")
    assert load_trips(f) == []


def test_format_history_empty_message():
    assert format_history([]) == "No trips saved yet."


def test_format_history_shows_trip():
    text = format_history([{"start": "A", "end": "B", "vehicle": "car"}])
    assert "A -> B" in text


def test_save_trip_adds_timestamp(tmp_path):
    f = tmp_path / "history.json"
    saved = save_trip(f, {"start": "A", "end": "B"})
    assert "saved_at" in saved


def test_file_with_wrong_format_returns_empty_list(tmp_path):
    f = tmp_path / "history.json"
    f.write_text('{"not": "a list"}')
    assert load_trips(f) == []
