import pytest
import json
from unittest.mock import patch
from app import app, build_welcome_message


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


MOCK_WEATHER = {"city": "New York", "temperature_f": 72.0, "temperature_c": 22.2}
MOCK_TIME = "10:30:00 AM"
MOCK_DATE = "Tuesday, June 17, 2026"


# ── build_welcome_message ─────────────────────────────────────────────────────

class TestBuildWelcomeMessage:
    def test_basic_name(self):
        assert build_welcome_message("Alice") == "Welcome back, Alice!"

    def test_strips_whitespace(self):
        assert build_welcome_message("  Bob  ") == "Welcome back, Bob!"

    def test_multiword_name(self):
        assert build_welcome_message("John Doe") == "Welcome back, John Doe!"

    def test_empty_name_raises(self):
        with pytest.raises(ValueError):
            build_welcome_message("")

    def test_whitespace_only_raises(self):
        with pytest.raises(ValueError):
            build_welcome_message("   ")


# ── GET / ─────────────────────────────────────────────────────────────────────

class TestIndexRoute:
    def test_returns_200(self, client):
        res = client.get("/")
        assert res.status_code == 200

    def test_returns_html(self, client):
        res = client.get("/")
        assert b"<!DOCTYPE html>" in res.data or b"html" in res.data.lower()

    def test_contains_form_input(self, client):
        res = client.get("/")
        assert b"nameInput" in res.data or b"name" in res.data.lower()


# ── POST /greet ───────────────────────────────────────────────────────────────

class TestGreetRoute:
    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_valid_name_returns_200(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Alice"})
        assert res.status_code == 200

    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_welcome_message_in_response(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Alice"})
        data = res.get_json()
        assert data["message"] == "Welcome back, Alice!"

    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_response_contains_time(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Bob"})
        data = res.get_json()
        assert data["time"] == MOCK_TIME

    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_response_contains_weather(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Carol"})
        data = res.get_json()
        assert data["weather"]["temperature_f"] == 72.0
        assert data["weather"]["city"] == "New York"

    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_response_contains_date(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Dave"})
        data = res.get_json()
        assert data["date"] == MOCK_DATE

    def test_empty_name_returns_400(self, client):
        res = client.post("/greet", json={"name": ""})
        assert res.status_code == 400

    def test_missing_name_key_returns_400(self, client):
        res = client.post("/greet", json={})
        assert res.status_code == 400

    def test_whitespace_name_returns_400(self, client):
        res = client.post("/greet", json={"name": "   "})
        assert res.status_code == 400

    def test_no_json_body_returns_400(self, client):
        res = client.post("/greet", data="not json", content_type="text/plain")
        assert res.status_code == 400

    @patch("app.get_weather_safe", return_value=MOCK_WEATHER)
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_name_with_leading_trailing_spaces(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "  Eve  "})
        data = res.get_json()
        assert data["message"] == "Welcome back, Eve!"

    @patch("app.get_weather_safe", return_value={
        "city": "New York", "temperature_f": None, "temperature_c": None, "error": "Unavailable"
    })
    @patch("app.get_current_time", return_value=MOCK_TIME)
    @patch("app.get_current_date", return_value=MOCK_DATE)
    def test_weather_error_still_returns_200(self, mock_date, mock_time, mock_weather, client):
        res = client.post("/greet", json={"name": "Frank"})
        assert res.status_code == 200
        data = res.get_json()
        assert "error" in data["weather"]
