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


def test_parse_measurement_whitespace_and_types():
    assert parse_measurement(" Köln ; 14:21 ; 21.7 ") == ("Köln", 861, 21.7)
    assert parse_measurement("Extrem;00:00;-250.0") == ("Extrem", 0, -250.0)

    city, time, temp = parse_measurement("Hamburg;12:00;20")
    assert (city, time, temp) == ("Hamburg", 720, 20.0)
    assert isinstance(temp, float)


@pytest.mark.parametrize(
    "invalid_line",
    [
        None,
        123,
        ["Köln", "14:21", "21.7"],
        "",
        "Köln;14:21",
        "Köln;14:21;21.7;extra",
        ";14:21;21.7",
        "   ;14:21;21.7",
        "Köln;24:00;21.7",
        "Köln;14:21;warm",
        "Köln;14:21;21,7",
    ],
)
def test_parse_measurement_invalid_inputs(invalid_line):
    with pytest.raises(ValueError):
        parse_measurement(invalid_line)


def test_filter_by_temperature_inclusive_duplicates_and_no_mutation():
    measurements = [
        ("Köln", 600, 10.0),
        ("Bonn", 610, 15.0),
        ("Köln", 600, 10.0),
        ("Berlin", 620, 20.0),
        ("Hamburg", 630, 9.9),
        ("München", 640, 20.1),
    ]
    original = copy.deepcopy(measurements)

    result = filter_by_temperature(measurements, 10.0, 20.0)

    assert result == [
        ("Köln", 600, 10.0),
        ("Bonn", 610, 15.0),
        ("Köln", 600, 10.0),
        ("Berlin", 620, 20.0),
    ]
    assert measurements == original
    assert result is not measurements
    assert filter_by_temperature(measurements, 15.0, 15.0) == [("Bonn", 610, 15.0)]


def test_average_temperature_case_sensitivity_and_missing_city():
    measurements = [
        ("Köln", 600, 10.0),
        ("köln", 610, 50.0),
        ("Köln", 620, 20.0),
    ]
    original = copy.deepcopy(measurements)

    assert average_temperature(measurements, "Köln") == pytest.approx(15.0)
    assert measurements == original

    with pytest.raises(ValueError):
        average_temperature([], "Köln")
    with pytest.raises(ValueError):
        average_temperature([("köln", 600, 20.0)], "Köln")


def test_hottest_measurement_negative_same_time_tie_and_empty():
    negative = [
        ("Köln", 600, -10.0),
        ("Bonn", 700, -2.5),
        ("Berlin", 800, -5.0),
    ]
    assert hottest_measurement(negative) == ("Bonn", 700, -2.5)

    same_time_tie = [
        ("Köln", 700, 30.0),
        ("Bonn", 700, 30.0),
        ("Berlin", 800, 30.0),
    ]
    original = copy.deepcopy(same_time_tie)
    assert hottest_measurement(same_time_tie) == ("Köln", 700, 30.0)
    assert same_time_tie == original

    with pytest.raises(ValueError):
        hottest_measurement([])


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



import copy
import pytest


def test_parse_measurement_whitespace_extremes_and_float_return():
    assert parse_measurement(" Köln ; 14:21 ; 21.7 ") == ("Köln", 861, 21.7)
    assert parse_measurement("Extrem;00:00;-500.0") == ("Extrem", 0, -500.0)
    assert parse_measurement("Extrem;23:59;999.9") == ("Extrem", 1439, 999.9)

    city, time, temp = parse_measurement("Hamburg;12:00;20")
    assert (city, time, temp) == ("Hamburg", 720, 20.0)
    assert isinstance(temp, float)


@pytest.mark.parametrize(
    "invalid_line",
    [
        None,
        123,
        ["Köln", "14:21", "21.7"],
        "",
        "Köln;14:21",
        "Köln;14:21;21.7;extra",
        ";14:21;21.7",
        "   ;14:21;21.7",
        "Köln;24:00;21.7",
        "Köln;14:21;warm",
        "Köln;14:21;21,7",
    ],
)
def test_parse_measurement_invalid_types_and_formats(invalid_line):
    with pytest.raises(ValueError):
        parse_measurement(invalid_line)


def test_filter_by_temperature_boundaries_duplicates_order_and_copy():
    measurements = [
        ("Berlin", 800, 20.0),
        ("Köln", 600, 10.0),
        ("Bonn", 700, 15.0),
        ("Köln", 600, 10.0),
        ("Hamburg", 500, 9.9),
        ("München", 900, 20.1),
    ]
    original = copy.deepcopy(measurements)

    result = filter_by_temperature(measurements, 10.0, 20.0)
    assert result == [
        ("Berlin", 800, 20.0),
        ("Köln", 600, 10.0),
        ("Bonn", 700, 15.0),
        ("Köln", 600, 10.0),
    ]
    assert measurements == original
    assert result is not measurements
    assert filter_by_temperature(measurements, 15.0, 15.0) == [("Bonn", 700, 15.0)]

    all_match = [("Köln", 600, 12.0), ("Bonn", 700, 14.0)]
    copied = filter_by_temperature(all_match, 10.0, 20.0)
    assert copied == all_match
    assert copied is not all_match

    with pytest.raises(ValueError):
        filter_by_temperature([], 5.0, 4.0)


def test_average_temperature_case_duplicates_fraction_and_errors():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 600, 10.0),
        ("köln", 610, 50.0),
        ("Köln", 700, 11.5),
    ]
    original = copy.deepcopy(measurements)

    assert average_temperature(measurements, "Köln") == pytest.approx(10.5)
    assert measurements == original

    with pytest.raises(ValueError):
        average_temperature([], "Köln")
    with pytest.raises(ValueError):
        average_temperature([("köln", 600, 20.0)], "Köln")


def test_hottest_measurement_negative_same_time_tie_and_empty():
    negative = [
        ("Köln", 600, -10.0),
        ("Bonn", 700, -2.5),
        ("Berlin", 800, -5.0),
    ]
    assert hottest_measurement(negative) == ("Bonn", 700, -2.5)

    same_time_tie = [
        ("Köln", 700, 30.0),
        ("Bonn", 700, 30.0),
        ("Berlin", 800, 30.0),
    ]
    original = copy.deepcopy(same_time_tie)
    assert hottest_measurement(same_time_tie) == ("Köln", 700, 30.0)
    assert same_time_tie == original

    with pytest.raises(ValueError):
        hottest_measurement([])


import copy
import pytest


def test_parse_measurement_whitespace_extremes_and_float_return():
    assert parse_measurement(" Köln ; 14:21 ; 21.7 ") == ("Köln", 861, 21.7)
    assert parse_measurement("Extrem;00:00;-500.0") == ("Extrem", 0, -500.0)
    assert parse_measurement("Extrem;23:59;999.9") == ("Extrem", 1439, 999.9)

    city, time, temp = parse_measurement("Hamburg;12:00;20")
    assert (city, time, temp) == ("Hamburg", 720, 20.0)
    assert isinstance(temp, float)


@pytest.mark.parametrize(
    "invalid_line",
    [
        None,
        123,
        ["Köln", "14:21", "21.7"],
        "",
        "Köln;14:21",
        "Köln;14:21;21.7;extra",
        ";14:21;21.7",
        "   ;14:21;21.7",
        "Köln;24:00;21.7",
        "Köln;14:21;warm",
        "Köln;14:21;21,7",
    ],
)
def test_parse_measurement_invalid_types_and_formats(invalid_line):
    with pytest.raises(ValueError):
        parse_measurement(invalid_line)


def test_filter_by_temperature_boundaries_duplicates_order_and_copy():
    measurements = [
        ("Berlin", 800, 20.0),
        ("Köln", 600, 10.0),
        ("Bonn", 700, 15.0),
        ("Köln", 600, 10.0),
        ("Hamburg", 500, 9.9),
        ("München", 900, 20.1),
    ]
    original = copy.deepcopy(measurements)

    result = filter_by_temperature(measurements, 10.0, 20.0)
    assert result == [
        ("Berlin", 800, 20.0),
        ("Köln", 600, 10.0),
        ("Bonn", 700, 15.0),
        ("Köln", 600, 10.0),
    ]
    assert measurements == original
    assert result is not measurements
    assert filter_by_temperature(measurements, 15.0, 15.0) == [("Bonn", 700, 15.0)]

    all_match = [("Köln", 600, 12.0), ("Bonn", 700, 14.0)]
    copied = filter_by_temperature(all_match, 10.0, 20.0)
    assert copied == all_match
    assert copied is not all_match

    with pytest.raises(ValueError):
        filter_by_temperature([], 5.0, 4.0)
