#!/usr/bin/env python3
"""Exchange an authorization code for tokens and save adc.json.

Usage:
  printf '%s' 'CODE' | python3 exchange_code.py

The code comes from the redirect URL after approving the auth URL
(http://localhost/?code=...). It is single-use: exchange it promptly
and never paste it into chat, a file, or a log.

Saves adc.json (mode 600 if your umask allows) with an authorized-user
credential: client id/secret, refresh token, quota project id.
Never share adc.json or client_secret.json.
"""
import json
import sys
import urllib.parse
import urllib.request

code = sys.stdin.read().strip()
with open("client_secret.json") as f:
    inst = json.load(f)["installed"]

data = urllib.parse.urlencode({
    "code": code,
    "client_id": inst["client_id"],
    "client_secret": inst["client_secret"],
    "redirect_uri": "http://localhost",
    "grant_type": "authorization_code",
}).encode()

req = urllib.request.Request(
    "https://oauth2.googleapis.com/token",
    data=data,
    headers={"Content-Type": "application/x-www-form-urlencoded"},
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        tok = json.load(resp)
except Exception as e:
    body = ""
    try:
        body = e.read().decode()
    except Exception:
        pass
    print("TOKEN_EXCHANGE_FAILED:", e, body, file=sys.stderr)
    sys.exit(1)

print("TOKEN_EXCHANGE_OK scope=", tok.get("scope"), "expires_in=", tok.get("expires_in"))
adc = {
    "client_id": inst["client_id"],
    "client_secret": inst["client_secret"],
    "refresh_token": tok["refresh_token"],
    "type": "authorized_user",
    "universe_domain": "googleapis.com",
    "quota_project_id": inst["project_id"],
}
with open("adc.json", "w") as f:
    json.dump(adc, f)
print("ADC_SAVED")
