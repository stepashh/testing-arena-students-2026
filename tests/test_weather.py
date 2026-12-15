"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""
import pytest
from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)

@pytest.mark.parametrize(
    "time_text, expected",
    [
        ("00:00", 0),
        ("23:59", 1439),
        ("09:05", 545),
        ("9:05", 545),
        ("9:5", 545),
        ("0:0", 0),
    ],
)
def test_parse_time_boundaries_and_leading_zeros(time_text, expected):
    assert parse_time(time_text) == expected


@pytest.mark.parametrize(
    "invalid_time",
    [
        "",
        "1421",
        "14:21:00",
        "14:",
        ":21",
        "ab:cd",
        "12:ab",
        "12.5:00",
        "24:00",
        "23:60",
        "-1:00",
        "12:-1",
    ],
)
def test_parse_time_invalid_inputs(invalid_time):
    with pytest.raises(ValueError):
        parse_time(invalid_time)

def test_parse_time_regular_time():
    assert parse_time("14:21") == 861


def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)

def test_parse_measurement_valid_float_notations():
    assert parse_measurement("Köln;12:00;+12.5") == ("Köln", 720, 12.5)
    assert parse_measurement("Köln;12:00;.5") == ("Köln", 720, 0.5)
    assert parse_measurement("Köln;12:00;1e1") == ("Köln", 720, 10.0)


def test_filter_by_temperature_no_matches_and_negative_invalid_bounds():
    measurements = [
        ("Köln", 600, -10.0),
        ("Bonn", 700, 35.0),
    ]
    assert filter_by_temperature(measurements, 0.0, 20.0) == []

    with pytest.raises(ValueError):
        filter_by_temperature(measurements, -2.0, -5.0)

def test_parse_measurement_valid_float_notations():
    assert parse_measurement("Köln;12:00;+12.5") == ("Köln", 720, 12.5)
    assert parse_measurement("Köln;12:00;.5") == ("Köln", 720, 0.5)
    assert parse_measurement("Köln;12:00;1e1") == ("Köln", 720, 10.0)


def test_filter_by_temperature_no_matches_and_negative_invalid_bounds():
    measurements = [
        ("Köln", 600, -10.0),
        ("Bonn", 700, 35.0),
    ]
    assert filter_by_temperature(measurements, 0.0, 20.0) == []

    with pytest.raises(ValueError):
        filter_by_temperature(measurements, -2.0, -5.0)


def test_average_temperature_exact_city_match_only():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln-Nord", 610, 40.0),
        ("Alt-Köln", 620, 40.0),
        (" Köln ", 630, 40.0),
        ("Köln", 640, 20.0),
    ]
    assert average_temperature(measurements, "Köln") == pytest.approx(15.0)


def test_hottest_measurement_tuple_input_and_midnight_tie_breaker():
    measurements = (
        ("Köln", 600, 25.0),
        ("Bonn", 0, 25.0),
        ("Berlin", 1200, 25.0),
    )
    assert hottest_measurement(measurements) == ("Bonn", 0, 25.0)


def test_hottest_measurement_single_element_and_temp_beats_time():
    assert hottest_measurement([("Köln", 600, 0.0)]) == ("Köln", 600, 0.0)

    measurements = [
        ("Köln", 0, 20.0),
        ("Bonn", 1439, 20.1),
    ]
    assert hottest_measurement(measurements) == ("Bonn", 1439, 20.1)

