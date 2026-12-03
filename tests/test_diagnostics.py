from io import BytesIO
from unittest.mock import patch
import pytest
from scripts import health_monitor, incident_report


def test_healthy():
    response = BytesIO(b'{"status":"ok"}')
    response.status = 200
    with patch.object(health_monitor, "urlopen", return_value=response):
        assert health_monitor.monitor("http://localhost", 1, 0, 1) == 0


def test_consecutive_failures():
    with patch.object(health_monitor, "urlopen", side_effect=OSError()) as probe:
        assert health_monitor.monitor("http://localhost", 5, 0, 2) == 1
        assert probe.call_count == 2


def test_wrong_context():
    with patch.object(incident_report.subprocess, "check_output", return_value="other") as call:
        with pytest.raises(RuntimeError):
            incident_report.collect()
        assert call.call_count == 1


def test_zero_replicas():
    with patch.object(incident_report, "kubectl", side_effect=['{"spec":{"replicas":0},"status":{}}',
                                                             '{"items":[]}', '{"items":[]}']):
        assert incident_report.collect()["available"] == 0


def test_log_summary_omits_request_data():
    raw = 'INFO: 127.0.0.1:1234 - "GET /private?token=omit HTTP/1.1" 404 Not Found'
    assert incident_report.summarize_logs(raw) == {"sampled_lines": 1, "http_status_counts": {"404": 1}}
