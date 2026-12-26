"""Sign in with YouVersion once, then read the user's highlights and notes.

The first run opens a browser. Tokens are saved to ~/.youversion-tokens.json,
so later runs refresh them without the browser.

Add http://localhost:8000/callback as a callback URL for your app at
https://platform.youversion.com, then run:

    YOUVERSION_APP_KEY=... python examples/sign_in.py
"""

import http.server
import json
import os
import pathlib
import urllib.parse
import webbrowser

from youversion import Client, YouVersionError, auth

APP_KEY = os.environ["YOUVERSION_APP_KEY"]
REDIRECT_URI = "http://localhost:8000/callback"
TOKEN_FILE = pathlib.Path.home() / ".youversion-tokens.json"


def browser_sign_in() -> dict:
    sign_in = auth.authorize(
        APP_KEY,
        REDIRECT_URI,
        scopes=["profile", "email", "read_notes"],
        permissions=["highlights"],
    )
    tokens = {}

    class Callback(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            params = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(self.path).query))
            if params.get("state") != sign_in.state:
                self.send_error(400, "Unexpected state")
                return
            if "code" not in params:
                # First redirect: no code yet, so bounce through /auth/callback.
                self.send_response(302)
                self.send_header("Location", auth.callback_url(params["state"]))
                self.end_headers()
                return
            tokens.update(
                auth.exchange_code(
                    APP_KEY, params["code"], sign_in.code_verifier, REDIRECT_URI
                )
            )
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Signed in. You can close this tab.")

    server = http.server.HTTPServer(("localhost", 8000), Callback)
    print(f"Opening the browser. If it doesn't open, visit:\n{sign_in.url}")
    webbrowser.open(sign_in.url)
    while not tokens:
        server.handle_request()
    tokens["user"] = auth.user_info(tokens["id_token"], sign_in.nonce)
    return tokens


def load_tokens() -> dict:
    if TOKEN_FILE.exists():
        saved = json.loads(TOKEN_FILE.read_text())
        try:
            # Refresh tokens are single-use, so keep the new one.
            return {**saved, **auth.refresh_tokens(APP_KEY, saved["refresh_token"])}
        except YouVersionError as err:
            print(f"Saved sign-in expired ({err}). Signing in again.")
    return browser_sign_in()


def save_tokens(tokens: dict) -> None:
    # Owner-only permissions: these tokens give access to the user's account.
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(tokens, f)


tokens = load_tokens()
save_tokens(tokens)

user = tokens["user"]
print(f"Hello {user.get('name')} ({user['yvp_id']})")

client = Client(APP_KEY, access_token=tokens["access_token"])
print(json.dumps(client.get_highlights(3034, "JHN.3"), indent=2))
print(json.dumps(client.get_notes(page_size=5), indent=2))
