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


<!--
Test Suite & Mutant Mapping Summary:

- parse_time (M001, M002):
  - Boundaries ("00:00", "23:59") and optional leading zeros ("9:05", "9:5", "0:0").
  - Invalid formats and out-of-range values ("24:00", "23:60", "-1:00", non-numeric) raising ValueError.

- parse_measurement (M003, M004):
  - Whitespace stripping around fields, unclipped extreme temperatures (-500.0, 999.9), valid float notations (+12.5, .5, 1e1), and float return type for integer strings ("20" -> 20.0).
  - Non-string inputs (None, int, list), wrong field counts, whitespace-only city names, and invalid times/temperatures raising ValueError.

- filter_by_temperature (M005, M006):
  - Inclusive bounds (lower <= temp <= upper), single-point range (lower == upper), preservation of order and duplicate entries.
  - No mutation of input list, returning a new list object even when all items match, and ValueError when lower > upper (including negative bounds).

- average_temperature (M007, M008):
  - Exact city matching (rejecting substrings like "Köln-Nord" or padded " Köln ").
  - Case-sensitivity ("Köln" vs. "köln") and ValueError on empty input or missing city.

- hottest_measurement (M009, M010):
  - Immutable sequence support (tuple input), midnight timestamp (0), temperature priority over earlier time.
  - All-negative temperatures, first-occurrence tie-breaker when temperature and time are equal, and ValueError on empty input.
-->
