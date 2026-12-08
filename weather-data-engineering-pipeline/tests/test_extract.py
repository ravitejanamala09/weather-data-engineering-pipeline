import requests
import pytest
from weather_pipeline.extract import fetch_city_weather

class FakeResponse:
    def raise_for_status(self): pass
    def json(self):
        return {"current": {"time": "2026-12-08T04:00", "temperature_2m": 28}}

class FakeSession:
    def __init__(self, response=None): self.response = response or FakeResponse()
    def get(self, *args, **kwargs):
        self.args, self.kwargs = args, kwargs
        return self.response

def test_fetch_city_weather_uses_coordinates():
    city = {"city": "Kakinada", "latitude": 16.9, "longitude": 82.2}
    session = FakeSession()
    result = fetch_city_weather(city, session=session)
    assert result["city"] == "Kakinada"
    assert session.kwargs["params"]["latitude"] == 16.9
    assert result["payload"]["current"]["temperature_2m"] == 28

def test_fetch_rejects_missing_current():
    class BadResponse(FakeResponse):
        def json(self): return {}
    with pytest.raises(ValueError, match="missing current"):
        fetch_city_weather(
            {"city": "Test", "latitude": 0, "longitude": 0},
            session=FakeSession(BadResponse())
        )
