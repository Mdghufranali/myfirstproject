import pytest
import responses as resp_mock
from unittest.mock import patch
from weather import get_current_time, get_current_date, get_temperature, get_weather_safe


# ── get_current_time ──────────────────────────────────────────────────────────

class TestGetCurrentTime:
    def test_returns_string(self):
        result = get_current_time()
        assert isinstance(result, str)

    def test_format_am_pm(self):
        result = get_current_time()
        assert "AM" in result or "PM" in result

    def test_has_colons(self):
        result = get_current_time()
        assert result.count(":") == 2


# ── get_current_date ──────────────────────────────────────────────────────────

class TestGetCurrentDate:
    def test_returns_string(self):
        result = get_current_date()
        assert isinstance(result, str)

    def test_contains_comma(self):
        # Format: "Monday, January 01, 2026"
        result = get_current_date()
        assert "," in result

    def test_contains_four_digit_year(self):
        result = get_current_date()
        assert any(part.isdigit() and len(part) == 4 for part in result.split())


# ── get_temperature ───────────────────────────────────────────────────────────

MOCK_API_RESPONSE = {
    "current_weather": {
        "temperature": 68.0,
        "windspeed": 10.0,
        "weathercode": 0,
    }
}


class TestGetTemperature:
    @resp_mock.activate
    def test_successful_response(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            json=MOCK_API_RESPONSE,
            status=200,
        )
        result = get_temperature()
        assert result["city"] == "New York"
        assert result["temperature_f"] == 68.0
        assert result["temperature_c"] == 20.0

    @resp_mock.activate
    def test_custom_city(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            json=MOCK_API_RESPONSE,
            status=200,
        )
        result = get_temperature(51.5074, -0.1278, "London")
        assert result["city"] == "London"

    @resp_mock.activate
    def test_celsius_conversion(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            json={"current_weather": {"temperature": 32.0}},
            status=200,
        )
        result = get_temperature()
        assert result["temperature_c"] == 0.0

    @resp_mock.activate
    def test_api_error_raises(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            status=500,
        )
        with pytest.raises(Exception):
            get_temperature()

    @resp_mock.activate
    def test_network_error_raises(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            body=Exception("Connection refused"),
        )
        with pytest.raises(Exception):
            get_temperature()


# ── get_weather_safe ──────────────────────────────────────────────────────────

class TestGetWeatherSafe:
    @resp_mock.activate
    def test_returns_data_on_success(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            json=MOCK_API_RESPONSE,
            status=200,
        )
        result = get_weather_safe()
        assert result["temperature_f"] == 68.0
        assert "error" not in result

    @resp_mock.activate
    def test_returns_fallback_on_error(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            status=503,
        )
        result = get_weather_safe()
        assert result["temperature_f"] is None
        assert result["temperature_c"] is None
        assert "error" in result

    @resp_mock.activate
    def test_fallback_keeps_city(self):
        resp_mock.add(
            resp_mock.GET,
            "https://api.open-meteo.com/v1/forecast",
            body=Exception("Timeout"),
        )
        result = get_weather_safe(city="Chicago")
        assert result["city"] == "Chicago"
