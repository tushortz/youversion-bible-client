"""Sign in with YouVersion: OAuth 2.0 authorization code flow with PKCE.

1. `authorize(...)` gives a URL. Send the user's browser there.
2. YouVersion redirects to your `redirect_uri` with `state` (and
   `granted_permissions`). Send the browser on to `callback_url(state)`.
3. YouVersion redirects to `redirect_uri` again with `code` and `state`.
4. `exchange_code(...)` returns tokens. Pass `access_token` to `Client`.
"""

from __future__ import annotations

import base64
import hashlib
import json
import secrets
import urllib.parse
from typing import NamedTuple

from .client import API_HOST, request

SCOPES = ("openid", "profile", "email", "read_notes", "write_notes")


class AuthRequest(NamedTuple):
    """Keep `code_verifier`, `state` and `nonce` until the user comes back."""

    url: str
    code_verifier: str
    state: str
    nonce: str


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def authorize(
    app_key: str,
    redirect_uri: str,
    scopes: list[str] | tuple[str, ...] = ("openid", "profile", "email"),
    permissions: list[str] | tuple[str, ...] = (),
    host: str = API_HOST,
) -> AuthRequest:
    """Build the sign-in URL.

    `scopes` come from `SCOPES`; "openid" is always added. `permissions` asks for
    user data access; the API supports "highlights".
    """
    verifier = _b64url(secrets.token_bytes(32))
    state = _b64url(secrets.token_bytes(24))
    nonce = _b64url(secrets.token_bytes(24))
    params = {
        "response_type": "code",
        "client_id": app_key,
        "redirect_uri": redirect_uri.rstrip("/"),
        "scope": " ".join(sorted({"openid", *scopes})),
        "nonce": nonce,
        "state": state,
        "code_challenge": _b64url(hashlib.sha256(verifier.encode()).digest()),
        "code_challenge_method": "S256",
    }
    if permissions:
        params["requested_permissions"] = ",".join(sorted(permissions))
    url = f"https://{host}/auth/authorize?{urllib.parse.urlencode(params)}"
    return AuthRequest(url, verifier, state, nonce)


def callback_url(state: str, host: str = API_HOST) -> str:
    """Where to send the browser after the first redirect, to get the code."""
    return f"https://{host}/auth/callback?{urllib.parse.urlencode({'state': state})}"


def _token(form: dict[str, str], host: str) -> dict:
    return request(
        "POST",
        f"https://{host}/auth/token",
        {"Content-Type": "application/x-www-form-urlencoded"},
        urllib.parse.urlencode(form).encode(),
    )


def exchange_code(
    app_key: str, code: str, code_verifier: str, redirect_uri: str, host: str = API_HOST
) -> dict:
    """Swap the code for `{access_token, refresh_token, id_token, expires_in, scope}`."""
    return _token(
        {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": redirect_uri.rstrip("/"),
            "client_id": app_key,
            "code_verifier": code_verifier,
        },
        host,
    )


def refresh_tokens(app_key: str, refresh_token: str, host: str = API_HOST) -> dict:
    """New tokens. Refresh tokens are single-use, so store the new one."""
    return _token(
        {
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": app_key,
        },
        host,
    )


def user_info(id_token: str, nonce: str | None = None) -> dict:
    """Claims from the ID token: yvp_id (stable user id), name, email, profile_picture.

    The signature isn't checked. That's fine for a token you just got from
    `exchange_code` over HTTPS. To trust one from anywhere else, verify it
    against https://api.youversion.com/.well-known/jwks.json (RS256).
    """
    payload = id_token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    if nonce is not None and claims.get("nonce") != nonce:
        raise ValueError("ID token nonce doesn't match this sign-in")
    return claims
