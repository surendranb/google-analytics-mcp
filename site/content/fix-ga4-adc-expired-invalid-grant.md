---
slug: /fix-ga4-adc-expired-invalid-grant/
title: "Fix GA4 ADC Expired & invalid_grant Reauth Errors"
description: "Fix Google Analytics 4 MCP errors: ADCExpired, Reauthentication is needed, and invalid_grant when using gcloud application-default credentials."
group: errors
nav: "ADC Expired / invalid_grant"
order: 8
---

# Fix GA4 ADC Expired & `invalid_grant` Reauth Errors

**`ADCExpired`, `Reauthentication is needed`, and `invalid_grant` errors occur when your local `gcloud auth application-default login` user OAuth session expires under Google Workspace security policy.** Re-authenticate with the `analytics.readonly` scope for an instant fix, or switch `GOOGLE_APPLICATION_CREDENTIALS` to a non-expiring Service Account JSON key for automated agents and daily workflows.

| Error Text | Underlying Cause | Immediate Fix | Permanent Prevention |
| --- | --- | --- | --- |
| `Reauthentication is needed. Please run gcloud auth application-default login` | Local user ADC token expired | Run `gcloud auth application-default login --scopes=...` | Switch to Service Account JSON key |
| `invalid_grant: Token has been expired or revoked` | Workspace session cap (24h–14d) or revoked grant | Re-run ADC login and restart MCP client | Pin `GOOGLE_APPLICATION_CREDENTIALS` to `.json` key |
| `ADCExpired: Local gcloud Application Default Credentials expired` | `google-analytics-mcp` init caught expired user token | Call `setup_ga4_access` or reauth CLI | Use headless Service Account (`Viewer` role) |

## Which error messages indicate expired ADC credentials?

```text
google.auth.exceptions.RefreshError: Reauthentication is needed.
Please run `gcloud auth application-default login` to reauthenticate.
```

```text
('invalid_grant: Token has been expired or revoked.', {'error': 'invalid_grant'})
```

```text
ADCExpired: Local gcloud Application Default Credentials expired.
```

## Why this happens

When you authenticate with `gcloud auth application-default login` instead of a service account JSON key, Google issues a user OAuth refresh token tied to your Google Workspace or personal session policy. Google Workspace admins frequently set reauthentication lifetimes of 24 hours to 14 days. Once that window ends, the token fails on boot or mid-session.

## Fast Fix (Re-authenticate in 15 seconds)

Run this in your terminal (with the Analytics Data API scope if your org restricts default scopes):

```bash
gcloud auth application-default login \
  --scopes="https://www.googleapis.com/auth/analytics.readonly,https://www.googleapis.com/auth/cloud-platform"
```

Then restart your MCP client (`Claude Desktop`, `Claude Code`, `Cursor`, or `Codex`)—or call `setup_ga4_access` mid-session if your client supports it.

> **Important:** Make sure `GOOGLE_APPLICATION_CREDENTIALS` is **unset** when using `gcloud` ADC. If `GOOGLE_APPLICATION_CREDENTIALS` points to an old or missing file, the Google Auth library ignores your refreshed ADC token.

## Permanent Fix (Stop Tokens From Expiring)

If you run automated agents, headless shells, CI, or daily standups where interactive browser re-login breaks workflows, switch from user ADC to a **GCP Service Account JSON key**:

1. Create a read-only service account (`ga4-mcp-reader`) and download its JSON key ([4-command gcloud setup](/skills/gcp-setup/)).
2. Grant that service account email the **Viewer** role inside **Google Analytics → Admin → Property access management** ([9-step IAM guide](/iam/)).
3. Point `GOOGLE_APPLICATION_CREDENTIALS` at the absolute path of that JSON key in your MCP client config. Service account keys do not hit weekly user-session expirations.

## FAQ

### Why do I still get credential errors right after running `gcloud auth application-default login`?
An old `GOOGLE_APPLICATION_CREDENTIALS` environment variable overrides your refreshed `gcloud` ADC file; unset `GOOGLE_APPLICATION_CREDENTIALS` in your MCP client config or update it to a valid key.

### How often do `gcloud` ADC user tokens expire?
Google Workspace admins typically enforce reauthentication every `24 hours` to `14 days`, which breaks background automation unless you switch to a GCP Service Account JSON key.
