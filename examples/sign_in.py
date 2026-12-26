"""Sign in with YouVersion, then read the user's highlights and notes.

No local server: open the two printed URLs in any browser, approve, and paste
the final URL back. Works on a headless box too. After the first run, tokens
are cached in ~/.youversion-tokens.json and refreshed with no browser.

Register the callback URL for your app at https://platform.youversion.com. It
never has to load — the browser just lands on it and you copy the code out of
the address bar. Default: http://localhost:8000/callback

    YOUVERSION_APP_KEY=... python examples/sign_in.py
"""

import json
import os
import pathlib
import urllib.parse

from youversion import Client, YouVersionError, auth

APP_KEY = os.environ["YOUVERSION_APP_KEY"]
REDIRECT_URI = os.environ.get(
    "YOUVERSION_REDIRECT_URI", "http://localhost:8000/callback"
)
TOKEN_FILE = pathlib.Path.home() / ".youversion-tokens.json"


def sign_in() -> dict:
    req = auth.authorize(
        APP_KEY,
        REDIRECT_URI,
        scopes=["profile", "email", "read_notes"],
        permissions=["highlights"],
    )
    print(
        "\n1. Open this in a browser and approve:\n\n"
        f"   {req.url}\n\n"
        "   It redirects to a page with only ?state=... (no code yet).\n\n"
        "2. Then open this in the same browser:\n\n"
        f"   {auth.callback_url(req.state)}\n\n"
        f"   It redirects to {REDIRECT_URI}?code=...&state=...\n"
        "   The page won't load — that's fine. Copy the address bar.\n"
    )
    pasted = input("3. Paste the final URL (or just the code): ").strip()

    code = pasted
    if "?" in pasted or pasted.startswith("http"):
        params = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(pasted).query))
        if params.get("state") and params["state"] != req.state:
            raise SystemExit(
                "State doesn't match — start over, don't reuse an old URL."
            )
        code = params.get("code", "")
    if not code:
        raise SystemExit("No code found in what you pasted.")

    tokens = auth.exchange_code(APP_KEY, code, req.code_verifier, REDIRECT_URI)
    tokens["user"] = auth.user_info(tokens["id_token"], req.nonce)
    return tokens


def load_tokens() -> dict:
    if TOKEN_FILE.exists():
        saved = json.loads(TOKEN_FILE.read_text())
        try:
            # Refresh tokens are single-use, so keep the new one.
            return {**saved, **auth.refresh_tokens(APP_KEY, saved["refresh_token"])}
        except YouVersionError as err:
            print(f"Saved sign-in expired ({err}). Signing in again.")
    return sign_in()


def save_tokens(tokens: dict) -> None:
    # Owner-only: these tokens grant access to the user's account.
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(tokens, f)


tokens = load_tokens()
save_tokens(tokens)

user = tokens["user"]
print(f"\nHello {user.get('name')} ({user['yvp_id']})")

client = Client(APP_KEY, access_token=tokens["access_token"])
print(json.dumps(client.get_highlights(3034, "JHN.3"), indent=2))
print(json.dumps(client.get_notes(page_size=5), indent=2))
