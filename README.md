# YouVersion Bible Client

Python client and CLI for the official [YouVersion Platform API](https://developers.youversion.com/overview). It mirrors the official TypeScript SDK (`@youversion/platform-core`) in plain Python with no dependencies.

Full documentation is in [docs/](docs/source/index.rst). Build it with `make docs`.

## Install

```bash
pip install youversion-bible-client
```

## Get an app key

1. Sign up at [platform.youversion.com](https://platform.youversion.com) and create an app.
2. Accept the license for each Bible you want to show.
3. Copy the app key and set it:

```bash
export YOUVERSION_APP_KEY=your_app_key
```

## Use it

```python
from youversion import Client

client = Client()  # or Client("your_app_key")

votd = client.get_votd()                       # today's verse of the day
passage = client.get_passage(3034, votd["passage_id"])
print(passage["reference"], passage["content"])

bible = client.get_version(3034)               # Berean Standard Bible
print(bible["copyright"])                      # always show this with the text
```

Bible ids come from `get_versions("en")`. Passages use USFM ids: `JHN.3.16`, `JHN.3.16-18`, `JHN.3` or `GEN.INTRO`.

## CLI

Every method is a command. Arguments go in order, options as `--name=value`.

```bash
youversion get_votd
youversion get_passage 3034 JHN.3.16
youversion search_verses love 3034 --page_size=5
youversion --help
```

## What's covered

| Area | Methods |
|------|---------|
| Bibles | `get_versions`, `get_version`, `get_index`, `get_books`, `get_book`, `get_chapters`, `get_chapter`, `get_verses`, `get_verse`, `get_passage` |
| Verse of the day | `get_votd`, `get_all_votds` |
| Search | `search_verses`, `search_topics`, `search_images`, `search_videos`, `search_unified`, `get_suggested_queries`, `get_trending_queries` |
| Languages | `get_languages`, `get_language` |
| Images and videos | `get_images`, `get_image`, `get_videos`, `get_video` |
| Audio Bibles | `get_audio_bibles`, `get_audio_bible`, `get_audio_index`, `get_audio_books`, `get_audio_book`, `get_audio_chapters`, `get_audio_chapter` |
| Organizations | `get_organizations`, `get_organization`, `get_organization_bibles`, `get_playlists`, `get_playlist` |
| Fonts, licenses, apps | `get_fonts`, `get_font`, `get_font_stylesheet`, `get_licenses`, `get_app`, `get_permissions` |
| Highlights (signed in) | `get_highlights`, `create_highlight`, `delete_highlight` |
| Notes (signed in) | `get_notes`, `get_note`, `create_note`, `update_note`, `delete_note` |
| Data exchange (signed in) | `create_data_exchange_token`, `data_exchange_url` |
| Sign in | `auth.authorize`, `auth.callback_url`, `auth.exchange_code`, `auth.refresh_tokens`, `auth.user_info` |
| Helpers | `Client.paginate`, `parse_usfm_reference`, `get_adjacent_chapter` |

Methods return the API's JSON as dicts. Optional query params are keyword arguments:

```python
client.get_versions("en", fields=["id", "title"], page_size=50)

for bible in client.paginate(client.get_versions, "en"):
    print(bible["id"], bible["title"])
```

## Signed-in features

Highlights and notes need a user's access token from Sign in with YouVersion. [examples/sign_in.py](examples/sign_in.py) signs in once, saves the tokens and refreshes them on later runs.

```python
client = Client(access_token=tokens["access_token"])
client.create_highlight(3034, "JHN.3.16", "44aa44")
client.create_note("Read this again", passage={"bible_id": 3034, "passage_id": "JHN.3.16"})
```

## Errors

Any non-2xx response raises `YouVersionError` with `.status`, `.message` and `.retry_after` (set on 429).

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
make test lint docs build
```
