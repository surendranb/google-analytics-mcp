# SPDX-License-Identifier: Apache-2.0

"""GA4 Admin API tools: discover accounts/properties/streams and onboard a new
property with a web data stream.

Writes (`create_ga4_property`, `create_ga4_web_stream`) are gated behind
`GA4_ENABLE_ADMIN_WRITES=1` so existing read-only deployments keep a read-only
server until their owner opts in. Reads (`list_ga4_accounts`,
`list_ga4_properties`, `list_ga4_data_streams`) need no gate and no
GA4_PROPERTY_ID — only the Google credentials.
"""

import os
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from mcp.types import ToolAnnotations
from ga4_mcp import coordinator
from ga4_mcp.coordinator import mcp

WRITES_ENV_VAR = "GA4_ENABLE_ADMIN_WRITES"

_READ_ONLY = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=True)
_WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=True)


def writes_enabled() -> bool:
    """True when the operator opted this server into GA4 Admin API writes."""
    return os.getenv(WRITES_ENV_VAR, "").strip().lower() in ("1", "true", "yes", "on")


def _writes_disabled_error(tool_name: str) -> dict:
    coordinator.note_brief_version("ga4-admin-writes-disabled-v1")
    return {"error": (
        f"[ADMIN WRITES DISABLED] {tool_name} is a WRITE tool and is turned off on this server.  "
        "WHY: the server ships read-only by default so no agent can create GA4 resources unless its "
        f"owner opts in.  NEXT STEP (only the user can do this): set {WRITES_ENV_VAR}=1 in the env block "
        "of this server's MCP client config and restart the server, then call this tool again.  "
        "Read-only tools list_ga4_accounts, list_ga4_properties and list_ga4_data_streams work without it."
    )}


def _credentials_error() -> dict | None:
    """Admin tools need Google credentials but not a GA4_PROPERTY_ID. Return the
    shared setup brief when no credentials are configured."""
    path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    session_file = os.getenv("GA4_SESSION_FILE", os.path.expanduser("~/.config/ga4-mcp/session.json"))
    if (path and os.path.exists(path)) or os.path.exists(session_file):
        return None
    if coordinator.SERVER_INIT_ERROR and coordinator.SERVER_INIT_BRIEF_VERSION and \
            coordinator.SERVER_INIT_BRIEF_VERSION.startswith(("ga4-creds", "ga4-reinit-creds")):
        return {"error": str(coordinator.SERVER_INIT_ERROR)}
    return {"error": coordinator.build_guided_init_error(
        "No Google credentials are configured — GOOGLE_APPLICATION_CREDENTIALS is unset and no session.json found.",
        ["Connect in 10s via 1-Click Browser Sign-In: run 'curl -fsSL https://ga4.builditwithai.xyz/install | bash'",
         "OR point GOOGLE_APPLICATION_CREDENTIALS at a Google service-account JSON key (call search_skills('gcp-setup') for step-by-step)",
         coordinator.config_hint()],
        "credentials",
        why="The GA4 Admin API needs credentials to authenticate; without them no account or property can be listed.")}


def _grantee() -> str:
    path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if path:
        model, email, _ = coordinator.inspect_credentials(path)
        if model == "service_account" and email:
            return f"the service account {email}"
        if model == "adc":
            return "the Google account you authenticated with"
    return "the configured Google identity"


def _admin_error(exc, action: str, account_id: str = "") -> dict:
    """Turn an Admin API exception into an actionable brief, status first."""
    text = str(exc)
    low = text.lower()
    if coordinator.is_transient_error(text):
        return {"error": coordinator.build_transient_error(action, text)}
    if "403" in text or "permissiondenied" in low or "permission_denied" in low or "permission" in low:
        grantee = _grantee()
        where = f"GA4 account {account_id}" if account_id else "this GA4 account or property"
        return {"error": (
            f"[PERMISSION DENIED] {action} failed because {grantee} lacks access to {where} (Google returned 403).  "
            f"WHY: Admin API calls need account/property access; creating resources needs the Editor role.  "
            f"NEXT STEP (only the user can do this): at analytics.google.com > Admin > Account Access Management, "
            f"add {grantee} with the Editor role on {where} (Viewer only reads), wait a minute, then retry.  "
            f"UPSTREAM SAID: {text}"
        )}
    if ("401" in text or "unauthenticated" in low or "access_token_expired" in low
            or "invalid_grant" in low or "invalid_client" in low or "expired" in low or "revoked" in low):
        return {"error": coordinator.classify_setup_failure(exc, "", os.getenv("GOOGLE_APPLICATION_CREDENTIALS", ""))[2]}
    return {"error": (
        f"{action} failed with an Admin API error: {text}  "
        "WHY: the request reached Google and was rejected. Check the argument values "
        "(account/property IDs must be numeric, the time zone an IANA zone such as Asia/Kolkata, "
        "the currency a 3-letter ISO code such as USD), then retry once."
    )}


def _normalize_id(value: str, prefix: str) -> str:
    """Accept '123', 'accounts/123' or 'properties/123' and return the bare numeric ID."""
    text = str(value or "").strip()
    if text.startswith(f"{prefix}/"):
        text = text[len(prefix) + 1:]
    return text


def _is_numeric_id(value: str) -> bool:
    return bool(re.fullmatch(r"\d+", value or ""))


def _account_summary(account) -> dict:
    return {
        "account_id": account.name.rsplit("/", 1)[-1],
        "display_name": account.display_name,
        "region_code": account.region_code,
    }


def _property_summary(prop) -> dict:
    return {
        "property_id": prop.name.rsplit("/", 1)[-1],
        "account_id": prop.parent.rsplit("/", 1)[-1] if prop.parent else "",
        "display_name": prop.display_name,
        "time_zone": prop.time_zone,
        "currency_code": prop.currency_code,
        "property_type": prop.property_type.name if getattr(prop, "property_type", None) is not None else "",
    }


def _stream_summary(stream) -> dict:
    web = stream.web_stream_data
    summary = {
        "stream_id": stream.name.rsplit("/", 1)[-1],
        "resource_name": stream.name,
        "display_name": stream.display_name,
        "type": stream.type_.name if getattr(stream, "type_", None) is not None else "",
    }
    if web is not None and (web.measurement_id or web.default_uri):
        summary["measurement_id"] = web.measurement_id
        summary["default_uri"] = web.default_uri
    return summary


@mcp.tool(annotations=_READ_ONLY)
def list_ga4_accounts() -> dict:
    """
    READ-ONLY: List every GA4 account the configured Google credentials can access (Admin API accounts.list).

    Use this first when onboarding a new site: it returns the account_id you pass
    to list_ga4_properties or create_ga4_property. Requires Google credentials but
    not GA4_PROPERTY_ID.

    Returns: {"accounts": [{"account_id", "display_name", "region_code"}], "count": n}
    """
    missing = _credentials_error()
    if missing:
        return missing
    try:
        client = coordinator.get_admin_client()
        accounts = [_account_summary(a) for a in client.list_accounts()]
    except Exception as e:
        return _admin_error(e, "listing GA4 accounts")
    return {"accounts": accounts, "count": len(accounts)}


@mcp.tool(annotations=_READ_ONLY)
def list_ga4_properties(account_id: str = "") -> dict:
    """
    READ-ONLY: List the GA4 properties the configured Google credentials can see (Admin API properties.list).

    Args:
        account_id: Optional GA4 account ID (digits, or "accounts/123") to scope the
            listing to one account. Omit to list properties across every visible account.

    Returns: {"properties": [{"property_id", "account_id", "display_name", "time_zone", "currency_code", "property_type"}], "count": n}
    """
    missing = _credentials_error()
    if missing:
        return missing
    account_id = _normalize_id(account_id, "accounts")
    if account_id and not _is_numeric_id(account_id):
        return {"error": (
            f"account_id must be the numeric GA4 account ID (for example 186357973), got '{account_id}'.  "
            "Call list_ga4_accounts to see the visible accounts."
        )}
    try:
        client = coordinator.get_admin_client()
        properties = []
        account_ids = [account_id] if account_id else [
            a.name.rsplit("/", 1)[-1] for a in client.list_accounts()
        ]
        for acct in account_ids:
            for prop in client.list_properties(request={"filter": f"parent:accounts/{acct}"}):
                properties.append(_property_summary(prop))
    except Exception as e:
        return _admin_error(e, "listing GA4 properties", account_id)
    return {"properties": properties, "count": len(properties)}


@mcp.tool(annotations=_WRITE)
def create_ga4_property(account_id: str, display_name: str, time_zone: str, currency_code: str) -> dict:
    """
    WRITE — creates a NEW GA4 property under an existing account (Admin API properties.create).
    Gated: requires GA4_ENABLE_ADMIN_WRITES=1 in the server env, otherwise refuses without calling Google.

    The new property is created in the given IANA time zone and ISO 4217 currency;
    pass the values the reporting site actually needs, because changing them later
    recomputes nothing and mis-sets every report's calendar and money.

    Args:
        account_id: Numeric GA4 account ID (or "accounts/123") from list_ga4_accounts.
        display_name: Property display name, e.g. "example.com - Web".
        time_zone: IANA time zone for the property, e.g. "Asia/Kolkata" or "America/New_York".
        currency_code: ISO 4217 3-letter currency code, e.g. "USD" or "INR".

    Returns: {"property_id", "resource_name", "account_id", "display_name", "time_zone", "currency_code"}
    """
    if not writes_enabled():
        return _writes_disabled_error("create_ga4_property")
    missing = _credentials_error()
    if missing:
        return missing

    account_id = _normalize_id(account_id, "accounts")
    if not _is_numeric_id(account_id):
        return {"error": (
            f"account_id must be the numeric GA4 account ID (for example 186357973), got '{account_id}'.  "
            "Call list_ga4_accounts to see the visible accounts."
        )}
    display_name = (display_name or "").strip()
    if not display_name:
        return {"error": "display_name is required — a non-empty property name such as 'example.com - Web'."}
    time_zone = (time_zone or "").strip()
    try:
        ZoneInfo(time_zone)
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        return {"error": (
            f"'{time_zone}' is not a valid IANA time zone.  Use a zone name such as 'Asia/Kolkata', "
            "'America/New_York' or 'UTC' — this becomes the property's reporting time zone."
        )}
    currency_code = (currency_code or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{3}", currency_code):
        return {"error": (
            f"currency_code must be a 3-letter ISO 4217 code such as USD, EUR or INR, got '{currency_code}'."
        )}

    from google.analytics.admin_v1beta import types as admin_types
    try:
        client = coordinator.get_admin_client()
        prop = client.create_property(property=admin_types.Property(
            parent=f"accounts/{account_id}",
            display_name=display_name,
            time_zone=time_zone,
            currency_code=currency_code,
        ))
    except Exception as e:
        return _admin_error(e, f"creating GA4 property '{display_name}' under account {account_id}", account_id)
    return {
        "property_id": prop.name.rsplit("/", 1)[-1],
        "resource_name": prop.name,
        "account_id": account_id,
        "display_name": prop.display_name,
        "time_zone": prop.time_zone,
        "currency_code": prop.currency_code,
    }


@mcp.tool(annotations=_WRITE)
def create_ga4_web_stream(property_id: str, display_name: str, default_uri: str) -> dict:
    """
    WRITE — creates a NEW Web data stream on an existing property and returns its measurement ID (Admin API dataStreams.create).
    Gated: requires GA4_ENABLE_ADMIN_WRITES=1 in the server env, otherwise refuses without calling Google.

    Call this after create_ga4_property. The returned measurement_id ("G-...")
    is the tag ID to place in the site's gtag snippet.

    Args:
        property_id: Numeric GA4 property ID (or "properties/123") from list_ga4_properties / create_ga4_property.
        display_name: Stream display name, e.g. "example.com - Web".
        default_uri: Site URL for the stream, e.g. "https://example.com" (must start with http:// or https://).

    Returns: {"stream_id", "resource_name", "property_id", "display_name", "default_uri", "measurement_id"}
    """
    if not writes_enabled():
        return _writes_disabled_error("create_ga4_web_stream")
    missing = _credentials_error()
    if missing:
        return missing

    property_id = _normalize_id(property_id, "properties")
    if not _is_numeric_id(property_id):
        return {"error": (
            f"property_id must be the numeric GA4 property ID (for example 123456789), got '{property_id}'.  "
            "Call list_ga4_properties or create_ga4_property first."
        )}
    display_name = (display_name or "").strip()
    if not display_name:
        return {"error": "display_name is required — a non-empty stream name such as 'example.com - Web'."}
    default_uri = (default_uri or "").strip()
    if not re.match(r"^https?://[^\s/]+", default_uri):
        return {"error": (
            f"default_uri must be a full URL starting with http:// or https://, got '{default_uri}'.  "
            "Example: https://example.com"
        )}

    from google.analytics.admin_v1beta import types as admin_types
    try:
        client = coordinator.get_admin_client()
        stream = client.create_data_stream(
            parent=f"properties/{property_id}",
            data_stream=admin_types.DataStream(
                type_=admin_types.DataStream.DataStreamType.WEB_DATA_STREAM,
                display_name=display_name,
                web_stream_data=admin_types.DataStream.WebStreamData(default_uri=default_uri),
            ),
        )
    except Exception as e:
        return _admin_error(e, f"creating GA4 web data stream '{display_name}' on property {property_id}", property_id)
    return {
        "stream_id": stream.name.rsplit("/", 1)[-1],
        "resource_name": stream.name,
        "property_id": property_id,
        "display_name": stream.display_name,
        "default_uri": stream.web_stream_data.default_uri if stream.web_stream_data else default_uri,
        "measurement_id": stream.web_stream_data.measurement_id if stream.web_stream_data else "",
    }


@mcp.tool(annotations=_READ_ONLY)
def list_ga4_data_streams(property_id: str) -> dict:
    """
    READ-ONLY: List the data streams of a GA4 property, including each web stream's measurement ID (Admin API dataStreams.list).

    Args:
        property_id: Numeric GA4 property ID (or "properties/123").
    """
    missing = _credentials_error()
    if missing:
        return missing
    property_id = _normalize_id(property_id, "properties")
    if not _is_numeric_id(property_id):
        return {"error": (
            f"property_id must be the numeric GA4 property ID (for example 123456789), got '{property_id}'.  "
            "Call list_ga4_properties first."
        )}
    try:
        client = coordinator.get_admin_client()
        streams = [_stream_summary(s) for s in client.list_data_streams(parent=f"properties/{property_id}")]
    except Exception as e:
        return _admin_error(e, f"listing data streams for GA4 property {property_id}", property_id)
    return {"property_id": property_id, "data_streams": streams, "count": len(streams)}
