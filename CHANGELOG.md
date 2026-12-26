# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-12-26

### Changed

- Simplified the sign-in example to a single script with no local server: approve in a browser, paste the code back, and the token is cached and refreshed on later runs.
- Shortened the README and updated the documentation.

## [1.0.0] - 2026-12-20

Rewritten for the official [YouVersion Platform API](https://developers.youversion.com/overview). Not backward compatible with 0.x.

### Added

- `Client` covering the Platform API, with method names matching the official TypeScript SDK (`@youversion/platform-core`): Bibles, passages, verse of the day, languages, search, images, videos, audio Bibles, organizations, fonts, licenses, apps, highlights, notes, and data exchange.
- `youversion.auth` for Sign in with YouVersion (OAuth with PKCE), token exchange and refresh, and ID token claims.
- `parse_usfm_reference` and `get_adjacent_chapter` helpers.
- `Client.paginate` to iterate over paginated endpoints.
- `examples/sign_in.py`.

### Changed

- Authentication now uses an app key (`YOUVERSION_APP_KEY`) instead of a username and password.
- A single `youversion <method>` CLI command replaces the per-endpoint scripts.

### Removed

- Runtime dependencies: httpx, pydantic, pyjwt, and python-dotenv.
- Asynchronous client, Pydantic models, and the private API endpoints (moments, plans, events, friends, themes, bookmarks, badges, devices).
- `DOCS.md` and `note_to_markdown.py`.

## [0.4.0] - 2026-06-26

### Added

- Social endpoints: friends, friendships, notifications, and share/invite.
- Moments extras: comments, likes, moment colours and labels, and client-side moments.
- Events and devices: saved events, event search, and device registration.
- Theme catalogue, verse images, and video listing.
- Integration test suite that records each request and response under `results/integration/`.
- Unit tests for the HTTP client methods (`tests/test_http_client_endpoints.py`).
- `swagger.yaml` OpenAPI catalogue.

### Changed

- `get_bible_chapter`, `get_audio_chapter`, `get_moments_configuration`, and `get_moments_votd` use an unauthenticated HTTP client (Bearer tokens caused `authorization.not_allowed`).
- `get_themes` and `get_friend_suggestions` default to ISO 639-1 `language_tag="en"`.
- Rewrote the README, Sphinx docs, and examples.
- Migrated the build from Poetry to uv with the hatchling backend.

### Removed

- Retired endpoints that return 410/404 on the live API: `search_suggest`, `get_badge_items`, `search_moments`, `get_localization_items`, and their CLI commands.

### Fixed

- `delete_saved_event` and `register_device` request bodies.
- `verse_of_the_day` now requires authentication.
- Bible version lookup: `default_versions[].id` is a language id, not a Bible version id.

## [0.3.0] - 2025-10-11

### Added

- Sphinx documentation written in reStructuredText.
- API reference generated from docstrings.
- Examples covering sync and async usage, error handling, and advanced patterns.
- Sphinx build configuration with the autodoc, napoleon, and viewcode extensions.

### Changed

- Migrated the documentation from Markdown to reStructuredText.
- Reorganized the documentation into clear sections with navigation.

### Fixed

- Aligned the documentation with the current codebase.
- Added coverage for all public APIs.
- Updated examples to match current API usage.

## [0.2.1] - 2025-10-10

YouVersion made their API private, so some endpoints now require additional authentication and some calls may return authentication errors or be unavailable.

### Added

- Unit test suite with mocked I/O, organized by component (`test_config.py`, `test_models.py`, and others).
- `run_tests.py` test runner and `pytest.ini` with async support and coverage reporting.
- Synchronous and asynchronous clients (`SyncClient` and `AsyncClient`).
- OAuth2 authentication with `.env` support.
- Pydantic models that convert raw API responses into structured objects.
- Dynamic Next.js build id detection and endpoint-availability checks with fallbacks.
- Black and Ruff for formatting and linting, and VS Code debug configurations.

### Changed

- Refactored the architecture into separate authentication, HTTP, and data-processing components.
- Added abstract base classes for testability while keeping the existing API.
- Human-readable and JSON output options.

### Fixed

- Moved all imports to the top of files (PEP 8) and resolved circular imports.
- Fixed AsyncMock configuration in tests and async handling in the sync wrapper.

### Security

- Token-based OAuth2 authentication with credentials read from environment variables.

## [0.2.0] - 2025-10-10

### Added

- OAuth2 login.
- Reading user moments and notes.
- Documentation, examples, and a basic test structure.

### Changed

- Improved the API client, Pydantic models, and the command-line interface.

## [0.0.x] - 2018-10-26

### Added

- Initial API client with basic authentication, core Pydantic models, and a command-line interface.
