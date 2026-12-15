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

