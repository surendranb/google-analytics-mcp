---
slug: /fix-ga4-adc-expired-invalid-grant/
title: "Fix GA4 ADC Expired & invalid_grant Reauth Errors"
description: "Fix Google Analytics 4 MCP errors: ADCExpired, Reauthentication is needed, and invalid_grant when using gcloud application-default credentials."
group: errors
nav: "ADC Expired / invalid_grant"
order: 8
---

# Fix GA4 ADC Expired & `invalid_grant` Reauth Errors

If your GA4 MCP server (or Python `google-analytics-data` client) suddenly stops working after a week or two with an expired-credential error, your **Application Default Credentials (ADC)** user OAuth session expired.

## Exact error messages this covers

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
