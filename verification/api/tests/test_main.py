import pytest
from fastapi.testclient import TestClient
from app.main import app
from prometheus_client.parser import text_string_to_metric_families

client = TestClient(app)


@pytest.mark.parametrize("path,expected", [("/", {"service": "health-api"}), ("/ready", {"status": "ok"}), ("/health", {"status": "ok"})])
def test_routes(path, expected):
    response = client.get(path)
    assert response.status_code == 200
    assert response.json() == expected


def test_metrics_increment():
    def count():
        response = client.get("/metrics")
        assert "text/plain" in response.headers["content-type"]
        return sum(sample.value for family in text_string_to_metric_families(response.text)
                   for sample in family.samples if sample.name == "portfolio_requests_total"
                   and sample.labels == {"route": "/health", "method": "GET", "status": "200"})
    before = count()
    client.get("/health")
    assert count() == before + 1


def test_unknown_route():
    assert client.get("/arbitrary-path-123").status_code == 404
    assert "arbitrary-path-123" not in client.get("/metrics").text


def test_docs():
    assert client.get("/docs").status_code == 200
