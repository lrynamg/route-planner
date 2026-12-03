from unittest.mock import patch

import pytest

import api

A = (14.60, 120.98, "Manila")
B = (14.55, 121.02, "Makati")
C = (14.68, 121.04, "Quezon City")
GOOD_REPLY = (200, {"paths": [{"distance": 12500, "time": 900000}]})


@patch("api.get_json", return_value=GOOD_REPLY)
def test_route_with_a_stop_sends_three_points(mock_json):
    path, error = api.get_multi_route([A, B, C], "car", "fake-key")
    assert error is None
    assert path["distance"] == 12500
    assert mock_json.call_args.args[0].count("point=") == 3


@patch("api.get_json", return_value=GOOD_REPLY)
def test_get_route_still_works_for_two_points(mock_json):
    path, error = api.get_route(A, B, "car", "fake-key")
    assert error is None
    assert mock_json.call_args.args[0].count("point=") == 2


def test_too_few_points_rejected():
    path, error = api.get_multi_route([A], "car", "fake-key")
    assert path is None
    assert error


def test_too_many_points_rejected():
    path, error = api.get_multi_route([A, B, C, A, B, C], "car", "fake-key")
    assert path is None
    assert "maximum" in error


def test_same_place_twice_in_a_row_rejected():
    path, error = api.get_multi_route([A, B, B, C], "car", "fake-key")
    assert path is None
    assert "same place" in error


def test_start_and_destination_the_same_rejected():
    path, error = api.get_route(A, A, "car", "fake-key")
    assert path is None
    assert "same place" in error


@patch("api.get_json", return_value=(429, {}))
def test_rate_limit_message(mock_json):
    path, error = api.get_multi_route([A, B], "car", "fake-key")
    assert path is None
    assert "429" in error


@patch("api.get_json", return_value=(None, {"message": "Network error"}))
def test_network_error_message_returned(mock_json):
    path, error = api.get_multi_route([A, B], "car", "fake-key")
    assert path is None
    assert error == "Network error"


@patch("api.get_json", return_value=(200, {"paths": []}))
def test_empty_route_reply_handled(mock_json):
    path, error = api.get_multi_route([A, B], "car", "fake-key")
    assert path is None
    assert "No route" in error


@patch("api.get_json", return_value=(401, {}))
def test_rejected_key_ends_the_program(mock_json):
    with pytest.raises(SystemExit):
        api.get_multi_route([A, B], "car", "bad-key")
