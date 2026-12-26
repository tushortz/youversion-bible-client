# YouVersion Bible Client

A minimal, dependency-free Python client and CLI for the official
[YouVersion Platform API](https://developers.youversion.com). Method names
mirror the official TypeScript SDK (`@youversion/platform-core`).

## Installation

```bash
pip install youversion-bible-client
```

Requires Python 3.10+.

## Quick start

Create an app at [platform.youversion.com](https://platform.youversion.com),
accept the license for any Bible you want to read, and set your key:

```bash
export YOUVERSION_APP_KEY=your_app_key
```

```python
from youversion import Client

client = Client()  # or Client("your_app_key")

votd = client.get_votd()                          # verse of the day
passage = client.get_passage(3034, votd["passage_id"])
print(passage["reference"], passage["content"])

print(client.search_verses("love", 3034)["verses"])
```

Bible IDs come from `get_versions("en")`. Passages use USFM references —
`JHN.3.16`, a range `JHN.3.16-18`, or a chapter `JHN.3`.

## CLI

Every method is a command; options are `--name=value`. Output is JSON.

```bash
youversion get_votd
youversion get_passage 3034 JHN.3.16
youversion search_verses love 3034 --page_size=5
youversion --help
```

## Authentication

Scripture is public (app key only). A user's **highlights** and **notes**
need that user to sign in once with
[Sign in with YouVersion](https://developers.youversion.com/sign-in-apis)
(OAuth + PKCE):

```python
client = Client(access_token=user_token)
client.get_notes()
client.create_highlight(3034, "JHN.3.16", "44aa44")
```

[`examples/sign_in.py`](examples/sign_in.py) runs the full flow, caches the
token, and refreshes it on later runs — no browser after the first time.

> **Register a callback URL on your app first. The example defaults to**
> `http://localhost:8000/callback`**, so add that in the portal (or set**
> `YOUVERSION_REDIRECT_URI` **to one you've already registered). Your own app uses**
> **its own redirect URI — a domain, or a custom scheme like** `yourapp://callback`**.**
>
> **NOTE: Youversion increased your hourly limit when you publish your app/make it live**

## Coverage

| Group | Methods |
|-------|---------|
| Bibles | `get_versions` `get_version` `get_index` `get_books` `get_book` `get_chapters` `get_chapter` `get_verses` `get_verse` `get_passage` |
| Verse of the day | `get_votd` `get_all_votds` |
| Search | `search_verses` `search_topics` `search_images` `search_videos` `search_unified` `get_suggested_queries` `get_trending_queries` |
| Languages | `get_languages` `get_language` |
| Media | `get_images` `get_image` `get_videos` `get_video` `get_audio_bibles` `get_audio_bible` `get_audio_index` `get_audio_books` `get_audio_book` `get_audio_chapters` `get_audio_chapter` |
| Organizations | `get_organizations` `get_organization` `get_organization_bibles` `get_playlists` `get_playlist` |
| Metadata | `get_fonts` `get_font` `get_font_stylesheet` `get_licenses` `get_app` `get_permissions` |
| Highlights | `get_highlights` `create_highlight` `delete_highlight` |
| Notes | `get_notes` `get_note` `create_note` `update_note` `delete_note` |
| Data exchange | `create_data_exchange_token` `data_exchange_url` |

Required values are positional; optional query params are keyword arguments.
List params (`fields`, `language_ranges`, ...) accept a Python list.
`Client.paginate(method, ...)` walks every page:

```python
for bible in client.paginate(client.get_versions, "en"):
    print(bible["id"], bible["title"])
```

Helpers: `parse_usfm_reference`, `get_adjacent_chapter`, and the `youversion.auth`
sign-in functions.

## Errors

Any non-2xx response raises `YouVersionError` with `.status`, `.message` and
`.retry_after` (set on HTTP 429).

```python
from youversion import YouVersionError

try:
    client.get_passage(3034, "JHN.99.1")
except YouVersionError as err:
    print(err.status, err.message)
```

## Development

```bash
uv sync
make test lint docs
```

## License

MIT
