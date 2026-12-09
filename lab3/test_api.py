"""Endpoint tests using FastAPI's in-process HTTP client."""
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
READINGS = [45, 46, 47, 48, 49, 50, 51, 52, 80, None]


def test_home():
    r = client.get("/")
    assert r.status_code == 200 and r.json()["status"] == "ready"


def test_sample():
    r = client.get("/dataset")
    assert r.status_code == 200
    assert r.json()["total"] == 10
    assert r.json()["records"][-1]["relative_humidity_percent"] is None


def test_summary():
    r = client.post("/actions/summary", json={"readings": READINGS})
    assert r.status_code == 200
    assert r.json() == {"total": 10, "valid": 9, "missing": 1, "mean": 52.0,
                        "median": 49.0, "population_std": pytest.approx(10.1325, abs=.0001),
                        "minimum": 45.0, "maximum": 80.0}


def test_one_reading():
    r = client.post("/actions/summary", json={"readings": [50]})
    assert r.status_code == 200 and r.json()["population_std"] == 0


def test_outliers():
    r = client.post("/actions/outliers", json={"readings": READINGS})
    assert r.status_code == 200
    data = r.json()
    assert (data["q1"], data["q3"], data["iqr"], data["lower_fence"], data["upper_fence"]) == (47, 51, 4, 41, 57)
    assert data["outliers"] == [{"index": 8, "value": 80.0}]


def test_constant_readings():
    r = client.post("/actions/outliers", json={"readings": [50]*4})
    assert r.status_code == 200 and r.json()["outliers"] == []


def test_range():
    r = client.post("/actions/range-check", json={"readings": READINGS, "lower": 45, "upper": 55})
    assert r.status_code == 200
    assert r.json()["within_range"] == 8 and r.json()["outside_percent"] == 11.1111
    assert r.json()["outside_range"] == [{"index": 8, "value": 80.0}]


@pytest.mark.parametrize("readings", [[], [-5], [101], ["abc"], [True], ["50"]])
def test_invalid_readings(readings):
    assert client.post("/actions/summary", json={"readings": readings}).status_code == 422


def test_all_missing():
    assert client.post("/actions/summary", json={"readings": [None]}).status_code == 400


def test_too_few_outliers():
    assert client.post("/actions/outliers", json={"readings": [45, 46, None]}).status_code == 400


def test_reversed_bounds():
    assert client.post("/actions/range-check", json={"readings": [50], "lower": 60, "upper": 40}).status_code == 422


def test_docs():
    for path in ("/docs", "/redoc"):
        assert client.get(path).status_code == 200
    schema = client.get("/openapi.json").json()
    assert schema["paths"]["/actions/outliers"]["post"]["operationId"] == "detectHumidityOutliers"


def test_missing_field():
    assert client.post("/actions/summary", json={}).status_code == 422


def test_malformed_json():
    assert client.post("/actions/summary", content='{', headers={"Content-Type": "application/json"}).status_code == 422


def test_unavailable_csv(monkeypatch, tmp_path):
    import main
    monkeypatch.setattr(main, "DATA", tmp_path / "missing.csv")
    assert client.get("/dataset").status_code == 500
