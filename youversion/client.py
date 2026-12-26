"""Client for the official YouVersion Platform API (https://developers.youversion.com)."""

from __future__ import annotations

import datetime
import json
import os
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections.abc import Callable, Iterator
from typing import Any

API_HOST = "api.youversion.com"
APP_KEY_ENV = "YOUVERSION_APP_KEY"

# The API wants these as repeated `name[]=value` params.
_ARRAY_PARAMS = {
    "bible_ids",
    "fields",
    "language_ranges",
    "organization_ids",
    "playlist_ids",
    "runtime_ranges",
    "stable_ids",
}
# Where paginated responses keep their items.
_ITEM_KEYS = ("data", "verses", "images", "videos")


class YouVersionError(Exception):
    """A non-2xx response. `status` is the HTTP code, `retry_after` is set on 429."""

    def __init__(self, status: int, message: str, retry_after: str | None = None):
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message
        self.retry_after = retry_after


def _encode(params: dict[str, Any]) -> str:
    pairs = []
    for key, value in params.items():
        if value is None:
            continue
        if key in _ARRAY_PARAMS:
            values = [value] if isinstance(value, (str, int)) else value
            pairs += [(f"{key}[]", v) for v in values]
        else:
            pairs.append(
                (key, str(value).lower() if isinstance(value, bool) else value)
            )
    return urllib.parse.urlencode(pairs)


def request(
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    data: bytes | None = None,
    timeout: float = 30,
) -> Any:
    """Send one HTTP request. Returns decoded JSON, text, or None for an empty body."""
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            body = res.read().decode()
            content_type = res.headers.get("Content-Type", "")
    except urllib.error.HTTPError as err:
        raw = err.read().decode(errors="replace")
        try:
            payload = json.loads(raw)
            message = (
                payload.get("message")
                or payload.get("error_description")
                or payload.get("error")
                or payload.get("fault", {}).get("faultstring")
                or raw
            )
        except ValueError:
            message = raw or err.reason
        message = str(message).strip()
        raise YouVersionError(
            err.code, message, err.headers.get("Retry-After")
        ) from None
    if not body:
        return None
    return json.loads(body) if "json" in content_type else body


class Client:
    """YouVersion Platform API client.

    Method names follow the official TypeScript SDK (`@youversion/platform-core`)
    in snake_case. Optional query params are passed as keyword arguments, e.g.
    `page_size=10`, `page_token=...`, `fields=["id", "title"]`. List params are
    sent as `name[]` for you.

    Args:
        app_key: Your app key from https://platform.youversion.com. Defaults to
            the `YOUVERSION_APP_KEY` environment variable.
        access_token: A signed-in user's OAuth token. Needed for highlights,
            notes, permissions and data exchange.
        accept_language: Locale for localized fields (languages, organizations,
            videos), e.g. "en" or "es".
    """

    def __init__(
        self,
        app_key: str | None = None,
        access_token: str | None = None,
        accept_language: str | None = None,
        host: str = API_HOST,
        timeout: float = 30,
    ):
        self.app_key = app_key or os.environ.get(APP_KEY_ENV)
        if not self.app_key:
            raise ValueError(f"Pass app_key or set {APP_KEY_ENV}")
        self.access_token = access_token
        self.accept_language = accept_language
        self.base_url = f"https://{host}"
        self.timeout = timeout

    def _call(self, method: str, path: str, body: dict | None = None, **params) -> Any:
        headers = {"X-YVP-App-Key": self.app_key, "Accept": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        if self.accept_language:
            headers["Accept-Language"] = self.accept_language
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode()
        query = _encode(params)
        url = f"{self.base_url}{path}" + (f"?{query}" if query else "")
        return request(method, url, headers, data, self.timeout)

    def _get(self, path: str, **params) -> Any:
        return self._call("GET", path, **params)

    @staticmethod
    def paginate(method: Callable[..., dict], *args, **kwargs) -> Iterator[dict]:
        """Yield every item across pages of a paginated method.

        Example: `for bible in client.paginate(client.get_versions, "en"): ...`
        """
        while True:
            page = method(*args, **kwargs) or {}
            key = next((k for k in _ITEM_KEYS if k in page), None)
            yield from page[key] if key else []
            if not page.get("next_page_token"):
                return
            kwargs["page_token"] = page["next_page_token"]

    # Bibles

    def get_versions(self, language_ranges: str | list[str], **params) -> dict:
        """List Bibles for the first matching language range ("*" for all).

        Params: all_available, license_id, fields, page_size, page_token.
        """
        return self._get("/v1/bibles", language_ranges=language_ranges, **params)

    def get_version(self, bible_id: int) -> dict:
        """Bible metadata: title, abbreviation, copyright, books, ..."""
        return self._get(f"/v1/bibles/{bible_id}")

    def get_index(self, bible_id: int) -> dict:
        """Every book, chapter and verse of a Bible in one call."""
        return self._get(f"/v1/bibles/{bible_id}/index")

    def get_books(self, bible_id: int, canon: str | None = None) -> dict:
        """Books, optionally filtered by canon: old_testament, new_testament, deuterocanon."""
        return self._get(f"/v1/bibles/{bible_id}/books", canon=canon)

    def get_book(self, bible_id: int, book_id: str) -> dict:
        return self._get(f"/v1/bibles/{bible_id}/books/{book_id}")

    def get_chapters(self, bible_id: int, book_id: str) -> dict:
        return self._get(f"/v1/bibles/{bible_id}/books/{book_id}/chapters")

    def get_chapter(self, bible_id: int, book_id: str, chapter: int | str) -> dict:
        return self._get(f"/v1/bibles/{bible_id}/books/{book_id}/chapters/{chapter}")

    def get_verses(self, bible_id: int, book_id: str, chapter: int | str) -> dict:
        return self._get(
            f"/v1/bibles/{bible_id}/books/{book_id}/chapters/{chapter}/verses"
        )

    def get_verse(
        self, bible_id: int, book_id: str, chapter: int | str, verse: int | str
    ) -> dict:
        return self._get(
            f"/v1/bibles/{bible_id}/books/{book_id}/chapters/{chapter}/verses/{verse}"
        )

    def get_passage(
        self,
        bible_id: int,
        passage_id: str,
        format: str = "text",
        include_headings: bool | None = None,
        include_notes: bool | None = None,
    ) -> dict:
        """Scripture text for a verse, range or chapter: "JHN.3.16", "JHN.3.16-18", "JHN.3".

        `format` is "text" or "html". Headings and notes apply to html only.
        Ranges can't cross chapters. Returns `{id, content, reference}`.
        """
        return self._get(
            f"/v1/bibles/{bible_id}/passages/{passage_id}",
            format=format,
            include_headings=include_headings,
            include_notes=include_notes,
        )

    # Verse of the day

    def get_all_votds(self, language_ranges: str | list[str] | None = None) -> dict:
        """The verse of the day for every day of the year."""
        return self._get("/v1/verse-of-the-days", language_ranges=language_ranges)

    def get_votd(
        self, day: int | None = None, language_ranges: str | list[str] | None = None
    ) -> dict:
        """Verse of the day for `day` (1-366), defaulting to today. Returns `{day, passage_id, image_id}`."""
        day = day or datetime.date.today().timetuple().tm_yday
        return self._get(
            f"/v1/verse-of-the-days/{day}", language_ranges=language_ranges
        )

    # Languages

    def get_languages(self, **params) -> dict:
        """Params: country, bibles_available, images_available, fields, page_size, page_token."""
        return self._get("/v1/languages", **params)

    def get_language(self, language_id: str) -> dict:
        return self._get(f"/v1/languages/{language_id}")

    # Search

    def get_suggested_queries(
        self, query: str, language_ranges: str | list[str]
    ) -> dict:
        """As-you-type search suggestions."""
        return self._get(
            "/v1/search-queries", query=query, language_ranges=language_ranges
        )

    def get_trending_queries(self, language_ranges: str | list[str]) -> dict:
        return self._get(
            "/v1/search-queries", language_ranges=language_ranges, trending=True
        )

    def search_verses(self, query: str, bible_id: int, **params) -> dict:
        """Verse references matching `query`. Params: user_intent, page_size, page_token."""
        return self._get("/v1/search-verses", query=query, bible_id=bible_id, **params)

    def search_images(self, query: str, bible_id: int, **params) -> dict:
        """Params: page_size, page_token."""
        return self._get("/v1/search-images", query=query, bible_id=bible_id, **params)

    def search_videos(self, query: str, **params) -> dict:
        """Params: organization_ids, page_size, page_token."""
        return self._get("/v1/search-videos", query=query, **params)

    def search_topics(self, query: str, language_ranges: str | list[str]) -> dict:
        return self._get(
            "/v1/search-topics", query=query, language_ranges=language_ranges
        )

    def search_unified(
        self, query: str, bible_id: int, language_ranges: str | list[str], **params
    ) -> dict:
        """Verses, topics, images and videos in one call. Params: user_intent, fields."""
        return self._get(
            "/v1/search-unified",
            query=query,
            bible_id=bible_id,
            language_ranges=language_ranges,
            **params,
        )

    # Organizations and videos

    def get_organizations(self, **params) -> dict:
        """Params: bible_ids, fields, page_size, page_token."""
        return self._get("/v1/organizations", **params)

    def get_organization(self, organization_id: str) -> dict:
        return self._get(f"/v1/organizations/{organization_id}")

    def get_organization_bibles(self, organization_id: str, **params) -> dict:
        return self._get(f"/v1/organizations/{organization_id}/bibles", **params)

    def get_playlists(self, organization_id: str, **params) -> dict | None:
        """Params: fields, page_size, page_token. None when there are no playlists."""
        return self._get(f"/v1/organizations/{organization_id}/playlists", **params)

    def get_playlist(self, organization_id: str, playlist_id: int) -> dict:
        return self._get(f"/v1/organizations/{organization_id}/playlists/{playlist_id}")

    def get_videos(self, **params) -> dict | None:
        """Params: organization_ids, playlist_ids, language_ranges, runtime_ranges, page_size, page_token."""
        return self._get("/v1/videos", **params)

    def get_video(self, video_id: str) -> dict:
        return self._get(f"/v1/videos/{video_id}")

    # Images

    def get_images(self, **params) -> dict | None:
        """Verse images. Params: passage_id, language_ranges, page_size, page_token."""
        return self._get("/v1/images", **params)

    def get_image(self, image_id: str, size: str | None = None) -> dict:
        """Resolve an image id (e.g. a VOTD image_id). `size`: thumb, card or full."""
        return self._get(f"/v1/images/{image_id}", size=size)

    # Audio Bibles

    def get_audio_bibles(self, **params) -> dict | None:
        """Params: bible_id, language_ranges, stable_ids, page_size, page_token."""
        return self._get("/v1/audio-bibles", **params)

    def get_audio_bible(self, audio_bible_id: str) -> dict:
        return self._get(f"/v1/audio-bibles/{audio_bible_id}")

    def get_audio_index(self, audio_bible_id: str) -> dict:
        return self._get(f"/v1/audio-bibles/{audio_bible_id}/index")

    def get_audio_books(self, audio_bible_id: str) -> dict:
        return self._get(f"/v1/audio-bibles/{audio_bible_id}/books")

    def get_audio_book(self, audio_bible_id: str, book_id: str) -> dict:
        return self._get(f"/v1/audio-bibles/{audio_bible_id}/books/{book_id}")

    def get_audio_chapters(self, audio_bible_id: str, book_id: str) -> dict:
        return self._get(f"/v1/audio-bibles/{audio_bible_id}/books/{book_id}/chapters")

    def get_audio_chapter(
        self, audio_bible_id: str, book_id: str, chapter: int | str
    ) -> dict:
        """Playback URLs, duration and per-verse timings for one chapter."""
        return self._get(
            f"/v1/audio-bibles/{audio_bible_id}/books/{book_id}/chapters/{chapter}"
        )

    # Fonts, licenses, apps

    def get_fonts(self) -> dict:
        return self._get("/v1/fonts")

    def get_font(self, font_id: int) -> dict:
        return self._get(f"/v1/fonts/{font_id}")

    def get_font_stylesheet(self, font_id: int) -> str:
        """The font's @font-face CSS."""
        return self._get(f"/v1/fonts/{font_id}/stylesheet")

    def get_licenses(self, **params) -> dict:
        """Params: bible_id, developer_id, all_available, content_type."""
        return self._get("/v1/licenses", **params)

    def get_app(self, app_id: str) -> dict:
        return self._get(f"/v1/apps/{app_id}")

    def get_permissions(self, app_id: str) -> dict:
        """Permissions the signed-in user granted your app. Needs `access_token`."""
        return self._get(f"/v1/apps/{app_id}/permissions")

    # Highlights (needs access_token and the "highlights" permission)

    def get_highlights(self, bible_id: int, passage_id: str) -> dict:
        """One `{bible_id, passage_id, color}` per highlighted verse."""
        return self._get("/v1/highlights", bible_id=bible_id, passage_id=passage_id)

    def create_highlight(
        self,
        bible_id: int,
        passage_id: str,
        color: str,
        request_id: str | None = None,
    ) -> dict:
        """Highlight a verse or range. `color` is lowercase hex without '#', e.g. "44aa44".

        Reuse `request_id` when retrying so the API doesn't create it twice.
        """
        body = {
            "request_id": request_id or str(uuid.uuid4()),
            "highlight": {
                "bible_id": bible_id,
                "passage_id": passage_id,
                "color": color.lstrip("#").lower(),
            },
        }
        return self._call("POST", "/v1/highlights", body)

    def delete_highlight(self, bible_id: int, passage_id: str) -> None:
        self._call("DELETE", f"/v1/highlights/{passage_id}", bible_id=bible_id)

    # Notes (needs access_token with read_notes / write_notes scopes)

    def get_notes(self, **params) -> dict | None:
        """Newest first. Params: passage_id, bible_id, page_size, page_token."""
        return self._get("/v1/notes", **params)

    def get_note(self, note_id: str) -> dict:
        return self._get(f"/v1/notes/{note_id}")

    def create_note(
        self,
        content: str,
        status: str = "private",
        request_id: str | None = None,
        **fields,
    ) -> dict:
        """Create a note. `status` is "private" or "public".

        Fields: title, color, passage ({bible_id, passage_id}), language_tag, tags.
        """
        body = {
            "request_id": request_id or str(uuid.uuid4()),
            "content": content,
            "status": status,
            **fields,
        }
        return self._call("POST", "/v1/notes", body)

    def update_note(self, note_id: str, **fields) -> dict:
        """Change only the given fields. Pass None to clear title, color, passage, language_tag or tags."""
        return self._call("PATCH", f"/v1/notes/{note_id}", fields)

    def delete_note(self, note_id: str) -> None:
        self._call("DELETE", f"/v1/notes/{note_id}")

    # Data exchange (lets an existing user grant extra permissions)

    def create_data_exchange_token(self, permissions: list[str]) -> dict:
        """Single-use token (5 min) for `data_exchange_url`. Needs `access_token`."""
        return self._call(
            "POST",
            "/data-exchange/token",
            {"requested_permissions": permissions},
        )

    def data_exchange_url(self, token: str) -> str:
        """Page where the user approves the permissions. Open it in a browser."""
        query = _encode({"token": token, "x-yvp-app-key": self.app_key})
        return f"{self.base_url}/data-exchange?{query}"
