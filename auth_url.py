#!/usr/bin/env python3
"""Build a plain authorization-code URL (no PKCE) for GA4 read-only access.

Usage:
  python3 auth_url.py

Reads client_secret.json (a Desktop-app OAuth client downloaded from
Google Cloud Console) and prints the URL to open in a browser plus the
state value. Approve only the analytics.readonly scope.

Why no PKCE: google-auth-oauthlib's InstalledAppFlow generates its PKCE
challenge in one process and loses the verifier in another, so the token
exchange then fails with "Missing code verifier". A plain code flow with
the client secret works for a Desktop client.
"""
import json
import secrets
import urllib.parse

with open("client_secret.json") as f:
    inst = json.load(f)["installed"]

state = secrets.token_urlsafe(24)
params = {
    "response_type": "code",
    "client_id": inst["client_id"],
    "redirect_uri": "http://localhost",
    "scope": "https://www.googleapis.com/auth/analytics.readonly",
    "state": state,
    "access_type": "offline",
    "prompt": "consent",
}
url = "https://accounts.google.com/o/oauth2/auth?" + urllib.parse.urlencode(params)
print("Open this URL in a browser and approve read-only Analytics access:")
print(url)
print("STATE:", state)
