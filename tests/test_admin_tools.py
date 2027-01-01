# SPDX-License-Identifier: Apache-2.0
"""GA4 Admin API tools: write gate, input validation, and mocked Admin client.

No network: the Admin service client is replaced by a fake, so these pin what
the server sends to Google and what it returns, including the opt-in gate that
keeps read-only deployments read-only.
"""

import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

os.environ.setdefault("GA4_MCP_INTERNAL", "1")

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import ga4_mcp.telemetry as t

t.TELEMETRY_DISABLED = True

import ga4_mcp.coordinator as coordinator  # noqa: E402
from ga4_mcp.tools import admin  # noqa: E402


@pytest.fixture(autouse=True)
def creds(tmp_path, monkeypatch):
    key = tmp_path / "service_account.json"
    key.write_text(json.dumps({
        "type": "service_account",
        "client_email": "ga4-bot@example.iam.gserviceaccount.com",
    }), encoding="utf-8")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", str(key))
    monkeypatch.delenv("GA4_ENABLE_ADMIN_WRITES", raising=False)
    monkeypatch.setenv("GA4_SESSION_FILE", str(tmp_path / "no-session.json"))
    monkeypatch.setattr(coordinator, "SERVER_INIT_ERROR", None)
    monkeypatch.setattr(coordinator, "SERVER_INIT_BRIEF_VERSION", None)
    return key


class _Pager(list):
    pass


class FakeAdminClient:
    def __init__(self):
        self.calls = []
        self.fail = None
        self.accounts = [
            SimpleNamespace(name="accounts/186357973", display_name="Surendran", region_code="IN"),
            SimpleNamespace(name="accounts/999", display_name="Other", region_code="US"),
        ]
        self.properties = [
            SimpleNamespace(
                name="properties/111222333", parent="accounts/186357973",
                display_name="example.com - Web", time_zone="Asia/Kolkata",
                currency_code="INR", property_type=SimpleNamespace(name="PROPERTY_TYPE_ORDINARY"),
            )
        ]
        self.streams = [
            SimpleNamespace(
                name="properties/111222333/dataStreams/444555",
                display_name="example.com - Web",
                type_=SimpleNamespace(name="WEB_DATA_STREAM"),
                web_stream_data=SimpleNamespace(measurement_id="G-ABC123", default_uri="https://example.com"),
            )
        ]

    def list_accounts(self):
        self.calls.append(("list_accounts", {}))
        if self.fail:
            raise self.fail
        return _Pager(self.accounts)

    def list_properties(self, request=None):
        self.calls.append(("list_properties", request))
        if self.fail:
            raise self.fail
        return _Pager(self.properties)

    def list_data_streams(self, parent=None):
        self.calls.append(("list_data_streams", {"parent": parent}))
        if self.fail:
            raise self.fail
        return _Pager(self.streams)

    def create_property(self, property=None):
        self.calls.append(("create_property", property))
        if self.fail:
            raise self.fail
        return SimpleNamespace(
            name="properties/777888999",
            parent=property.parent,
            display_name=property.display_name,
            time_zone=property.time_zone,
            currency_code=property.currency_code,
        )

    def create_data_stream(self, parent=None, data_stream=None):
        self.calls.append(("create_data_stream", {"parent": parent, "data_stream": data_stream}))
        if self.fail:
            raise self.fail
        return SimpleNamespace(
            name="properties/777888999/dataStreams/123456",
            display_name=data_stream.display_name,
            type_=data_stream.type_,
            web_stream_data=SimpleNamespace(
                measurement_id="G-NEWMEASURE",
                default_uri=data_stream.web_stream_data.default_uri,
            ),
        )


@pytest.fixture
def fake(monkeypatch):
    client = FakeAdminClient()
    monkeypatch.setattr(coordinator, "get_admin_client", lambda: client)
    return client


def test_write_tools_refuse_without_the_opt_in_gate(fake):
    for result in (
        admin.create_ga4_property("186357973", "example.com - Web", "Asia/Kolkata", "INR"),
        admin.create_ga4_web_stream("777888999", "example.com - Web", "https://example.com"),
    ):
        assert "ADMIN WRITES DISABLED" in result["error"]
        assert "GA4_ENABLE_ADMIN_WRITES" in result["error"]
        assert coordinator._classify_result(result) == ("error", "AdminWritesDisabled")
    assert fake.calls == []


def test_create_property_sends_time_zone_and_currency(fake, monkeypatch):
    monkeypatch.setenv("GA4_ENABLE_ADMIN_WRITES", "1")
    result = admin.create_ga4_property("accounts/186357973", "example.com - Web", "Asia/Kolkata", "inr")
    assert result == {
        "property_id": "777888999",
        "resource_name": "properties/777888999",
        "account_id": "186357973",
        "display_name": "example.com - Web",
        "time_zone": "Asia/Kolkata",
        "currency_code": "INR",
    }
    name, prop = fake.calls[-1]
    assert name == "create_property"
    assert prop.parent == "accounts/186357973"
    assert prop.display_name == "example.com - Web"
    assert prop.time_zone == "Asia/Kolkata"
    assert prop.currency_code == "INR"


def test_create_web_stream_returns_measurement_id(fake, monkeypatch):
    monkeypatch.setenv("GA4_ENABLE_ADMIN_WRITES", "1")
    result = admin.create_ga4_web_stream("properties/777888999", "example.com - Web", "https://example.com")
    assert result["measurement_id"] == "G-NEWMEASURE"
    assert result["stream_id"] == "123456"
    assert result["property_id"] == "777888999"
    name, call = fake.calls[-1]
    assert name == "create_data_stream"
    assert call["parent"] == "properties/777888999"
    assert call["data_stream"].display_name == "example.com - Web"
    assert call["data_stream"].web_stream_data.default_uri == "https://example.com"
    assert call["data_stream"].type_.name == "WEB_DATA_STREAM"


def test_create_tools_validate_inputs_before_calling_google(fake, monkeypatch):
    monkeypatch.setenv("GA4_ENABLE_ADMIN_WRITES", "1")
    bad_tz = admin.create_ga4_property("186357973", "Site", "Mars/Olympus", "USD")
    assert "not a valid IANA time zone" in bad_tz["error"]
    bad_currency = admin.create_ga4_property("186357973", "Site", "UTC", "US")
    assert "ISO 4217" in bad_currency["error"]
    bad_account = admin.create_ga4_property("abc", "Site", "UTC", "USD")
    assert "numeric GA4 account ID" in bad_account["error"]
    bad_uri = admin.create_ga4_web_stream("777888999", "Site", "example.com")
    assert "http://" in bad_uri["error"]
    bad_prop = admin.create_ga4_web_stream("G-ABC123", "Site", "https://example.com")
    assert "numeric GA4 property ID" in bad_prop["error"]
    assert fake.calls == []


def test_list_accounts_returns_ids_and_names(fake):
    result = admin.list_ga4_accounts()
    assert result == {
        "accounts": [
            {"account_id": "186357973", "display_name": "Surendran", "region_code": "IN"},
            {"account_id": "999", "display_name": "Other", "region_code": "US"},
        ],
        "count": 2,
    }


def test_list_properties_scopes_to_one_account(fake):
    result = admin.list_ga4_properties(account_id="186357973")
    assert result["count"] == 1
    assert result["properties"][0]["property_id"] == "111222333"
    assert result["properties"][0]["time_zone"] == "Asia/Kolkata"
    assert result["properties"][0]["currency_code"] == "INR"
    assert fake.calls[-1] == ("list_properties", {"filter": "parent:accounts/186357973"})


def test_list_properties_counts_each_account(fake):
    admin.list_ga4_properties(account_id="")
    calls = [c for c in fake.calls if c[0] == "list_properties"]
    assert [c[1]["filter"] for c in calls] == [
        "parent:accounts/186357973", "parent:accounts/999",
    ]


def test_list_data_streams_includes_measurement_id(fake):
    result = admin.list_ga4_data_streams("111222333")
    assert result == {
        "property_id": "111222333",
        "data_streams": [{
            "stream_id": "444555",
            "resource_name": "properties/111222333/dataStreams/444555",
            "display_name": "example.com - Web",
            "type": "WEB_DATA_STREAM",
            "measurement_id": "G-ABC123",
            "default_uri": "https://example.com",
        }],
        "count": 1,
    }


def test_permission_denied_names_grantee_and_editor_role(fake, monkeypatch):
    monkeypatch.setenv("GA4_ENABLE_ADMIN_WRITES", "1")
    fake.fail = Exception("403 PermissionDenied: The caller does not have permission")
    result = admin.create_ga4_property("186357973", "Site", "UTC", "USD")
    assert "PERMISSION DENIED" in result["error"]
    assert "ga4-bot@example.iam.gserviceaccount.com" in result["error"]
    assert "Editor" in result["error"]
    assert "GA4 account 186357973" in result["error"]


def test_missing_credentials_returns_setup_brief(fake, monkeypatch, tmp_path):
    monkeypatch.delenv("GOOGLE_APPLICATION_CREDENTIALS", raising=False)
    monkeypatch.setenv("GA4_SESSION_FILE", str(tmp_path / "missing.json"))
    result = admin.list_ga4_accounts()
    assert "error" in result
    assert "GOOGLE_APPLICATION_CREDENTIALS" in result["error"]
    assert fake.calls == []


def test_admin_tools_run_without_a_property_id_boot_error(fake, monkeypatch):
    """A missing GA4_PROPERTY_ID must not block admin discovery tools."""
    monkeypatch.setattr(coordinator, "SERVER_INIT_ERROR", "No GA4 Property ID is set")
    monkeypatch.setattr(coordinator, "SERVER_INIT_BRIEF_VERSION", "ga4-property-id-v1")
    assert "list_ga4_accounts" in coordinator._INIT_ERROR_EXEMPT
    result = admin.list_ga4_accounts()
    assert result["count"] == 2
