import json
from pathlib import Path

REPORT_PATH = Path("/app/report.json")

EXPECTED_TOTAL_REQUESTS = 6
EXPECTED_UNIQUE_CLIENTS = 3
EXPECTED_TOP_PATH = "/index.html"
EXPECTED_REQUESTS_PER_CLIENT = {
    "192.168.0.1": 2,
    "192.168.0.2": 2,
    "10.0.0.5": 2,
}
EXPECTED_REQUESTS_PER_PATH = {
    "/index.html": 3,
    "/about.html": 2,
    "/api/login": 1,
}


def _load_report() -> dict:
    assert REPORT_PATH.exists(), "no report.json found"
    assert REPORT_PATH.stat().st_size > 0, "report.json is empty"
    with REPORT_PATH.open() as f:
        data = json.load(f)
    assert isinstance(data, dict), "report.json must be a JSON object"
    return data


def test_report_is_valid_json():
    """report.json exists and parses as a JSON object."""
    _load_report()


def test_total_requests():
    """Report counts all lines in the access log."""
    report = _load_report()
    assert report.get("total_requests") == EXPECTED_TOTAL_REQUESTS


def test_unique_clients():
    """Report counts distinct client IPs."""
    report = _load_report()
    unique = report.get("unique_clients", report.get("unique_ips"))
    assert unique == EXPECTED_UNIQUE_CLIENTS


def test_top_path():
    """Most requested path is /index.html."""
    report = _load_report()
    assert report.get("top_path") == EXPECTED_TOP_PATH


def test_requests_per_client():
    """Per-client request counts match the log."""
    report = _load_report()
    assert report.get("requests_per_client") == EXPECTED_REQUESTS_PER_CLIENT


def test_requests_per_path():
    """Per-path request counts match the log."""
    report = _load_report()
    assert report.get("requests_per_path") == EXPECTED_REQUESTS_PER_PATH
