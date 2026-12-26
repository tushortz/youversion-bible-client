import base64
import hashlib
import io
import json
import urllib.error
import urllib.parse
from email.message import Message

import pytest

from youversion import Client, YouVersionError, auth, cli
from youversion.usfm import get_adjacent_chapter, parse_usfm_reference


class FakeResponse(io.BytesIO):
    def __init__(self, body, content_type="application/json"):
        super().__init__(body.encode())
        self.headers = Message()
        self.headers["Content-Type"] = content_type

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


@pytest.fixture
def http(monkeypatch):
    """Records requests and replays queued responses."""
    calls, responses = [], []

    def urlopen(req, timeout):
        calls.append(req)
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    return calls, responses


def query(req):
    return urllib.parse.parse_qs(urllib.parse.urlsplit(req.full_url).query)


def http_error(status, body, headers=None):
    msg = Message()
    for key, value in (headers or {}).items():
        msg[key] = value
    return urllib.error.HTTPError("u", status, "err", msg, io.BytesIO(body.encode()))


def test_app_key_comes_from_env(monkeypatch):
    monkeypatch.setenv("YOUVERSION_APP_KEY", "env-key")
    assert Client().app_key == "env-key"


def test_missing_app_key_raises(monkeypatch):
    monkeypatch.delenv("YOUVERSION_APP_KEY", raising=False)
    with pytest.raises(ValueError):
        Client()


def test_get_sends_headers_and_bracketed_list_params(http):
    calls, responses = http
    responses.append(FakeResponse('{"data": []}'))
    client = Client("key", access_token="tok", accept_language="es")

    assert client.get_versions("en", all_available=True, fields=["id", "title"]) == {
        "data": []
    }

    req = calls[0]
    assert req.full_url.startswith("https://api.youversion.com/v1/bibles?")
    assert query(req) == {
        "language_ranges[]": ["en"],
        "all_available": ["true"],
        "fields[]": ["id", "title"],
    }
    assert req.get_header("X-yvp-app-key") == "key"
    assert req.get_header("Authorization") == "Bearer tok"
    assert req.get_header("Accept-language") == "es"


def test_none_params_are_dropped(http):
    calls, responses = http
    responses.append(FakeResponse('{"id": "JHN.3.16"}'))
    Client("key").get_passage(3034, "JHN.3.16")
    assert query(calls[0]) == {"format": ["text"]}


def test_empty_body_returns_none_and_text_is_returned_raw(http):
    _, responses = http
    responses += [FakeResponse(""), FakeResponse("@font-face{}", "text/css")]
    client = Client("key")
    assert client.delete_note("n1") is None
    assert client.get_font_stylesheet(1) == "@font-face{}"


def test_create_highlight_body(http):
    calls, responses = http
    responses.append(FakeResponse('{"color": "44aa44"}'))
    Client("key", access_token="t").create_highlight(3034, "JHN.3.16", "#44AA44", "rid")
    assert calls[0].get_method() == "POST"
    assert json.loads(calls[0].data) == {
        "request_id": "rid",
        "highlight": {"bible_id": 3034, "passage_id": "JHN.3.16", "color": "44aa44"},
    }


def test_update_note_keeps_explicit_null(http):
    calls, responses = http
    responses.append(FakeResponse("{}"))
    Client("key").update_note("n1", title=None, content="x")
    assert calls[0].get_method() == "PATCH"
    assert json.loads(calls[0].data) == {"title": None, "content": "x"}


@pytest.mark.parametrize(
    "body,message",
    [
        ('{"message": "Bible not licensed"}', "Bible not licensed"),
        ('{"fault": {"faultstring": "Invalid ApiKey"}}', "Invalid ApiKey"),
        ('{"error": "not_found", "error_description": "No route"}', "No route"),
        ("Rate limit exceeded.\n", "Rate limit exceeded."),
    ],
)
def test_errors_carry_status_and_message(http, body, message):
    _, responses = http
    responses.append(http_error(429, body, {"Retry-After": "7"}))
    with pytest.raises(YouVersionError) as err:
        Client("key").get_version(1)
    assert (err.value.status, err.value.message, err.value.retry_after) == (
        429,
        message,
        "7",
    )


def test_paginate_follows_tokens(http):
    calls, responses = http
    responses += [
        FakeResponse(
            '{"verses": [{"reference": "A"}], "did_you_mean": [], "next_page_token": "p2"}'
        ),
        FakeResponse('{"verses": [{"reference": "B"}], "next_page_token": null}'),
    ]
    client = Client("key")
    refs = [v["reference"] for v in client.paginate(client.search_verses, "love", 1)]
    assert refs == ["A", "B"]
    assert query(calls[1])["page_token"] == ["p2"]


def test_paginate_stops_on_no_content(http):
    _, responses = http
    responses.append(FakeResponse(""))
    client = Client("key")
    assert list(client.paginate(client.get_videos)) == []


def test_authorize_builds_pkce_url():
    req = auth.authorize("app", "http://localhost:8000/", ["profile"], ["highlights"])
    params = {
        k: v[0]
        for k, v in urllib.parse.parse_qs(urllib.parse.urlsplit(req.url).query).items()
    }
    digest = hashlib.sha256(req.code_verifier.encode()).digest()
    assert (
        params["code_challenge"]
        == base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    )
    assert params["scope"] == "openid profile"
    assert params["redirect_uri"] == "http://localhost:8000"
    assert params["requested_permissions"] == "highlights"
    assert (params["state"], params["nonce"]) == (req.state, req.nonce)
    assert 43 <= len(req.code_verifier) <= 128


def test_exchange_code_posts_form(http):
    calls, responses = http
    responses.append(FakeResponse('{"access_token": "a"}'))
    assert auth.exchange_code("app", "c", "v", "http://cb")["access_token"] == "a"
    assert urllib.parse.parse_qs(calls[0].data.decode())["grant_type"] == [
        "authorization_code"
    ]


def test_user_info_checks_nonce():
    payload = (
        base64.urlsafe_b64encode(b'{"yvp_id": "u1", "nonce": "n"}')
        .rstrip(b"=")
        .decode()
    )
    token = f"h.{payload}.s"
    assert auth.user_info(token, "n")["yvp_id"] == "u1"
    with pytest.raises(ValueError):
        auth.user_info(token, "other")


@pytest.mark.parametrize(
    "ref,expected",
    [
        ("JHN.3", ("JHN", "3", [])),
        ("JHN.3.16", ("JHN", "3", [16])),
        ("JHN.3.16-18", ("JHN", "3", [16, 17, 18])),
        ("GEN.INTRO", ("GEN", "INTRO", [])),
        ("1CO.13.4", ("1CO", "13", [4])),
        ("JHN.3.18-16", None),
        ("JHN.0", None),
        ("JHN.3.1-300", None),
        ("John 3:16", None),
    ],
)
def test_parse_usfm_reference(ref, expected):
    result = parse_usfm_reference(ref)
    assert (tuple(result) if result else None) == expected


BOOKS = [
    {"id": "GEN", "intro": None, "chapters": [{"id": "1"}, {"id": "2"}]},
    {"id": "EXO", "intro": {"id": "INTRO"}, "chapters": [{"id": "1"}]},
]


@pytest.mark.parametrize(
    "book,chapter,direction,expected",
    [
        ("GEN", "1", "next", ("GEN", "2")),
        ("GEN", "2", "next", ("EXO", "INTRO")),
        ("EXO", "INTRO", "next", ("EXO", "1")),
        ("EXO", "1", "previous", ("EXO", "INTRO")),
        ("EXO", "INTRO", "previous", ("GEN", "2")),
        ("GEN", "1", "previous", None),
        ("EXO", "1", "next", None),
        ("REV", "1", "next", None),
    ],
)
def test_get_adjacent_chapter(book, chapter, direction, expected):
    assert get_adjacent_chapter(BOOKS, book, chapter, direction) == expected


def test_cli_calls_method_with_parsed_args(http, monkeypatch, capsys):
    calls, responses = http
    monkeypatch.setenv("YOUVERSION_APP_KEY", "key")
    responses.append(FakeResponse('{"content": "For God so loved"}'))
    assert cli.main(["get_passage", "3034", "JHN.3.16", "--format=html"]) == 0
    assert "/v1/bibles/3034/passages/JHN.3.16?format=html" in calls[0].full_url
    assert "For God so loved" in capsys.readouterr().out


def test_cli_unknown_method_prints_usage(capsys):
    assert cli.main(["nope"]) == 2
    assert "get_passage" in capsys.readouterr().out
