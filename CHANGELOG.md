# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-20

Rewritten for the official [YouVersion Platform API](https://developers.youversion.com/overview). Not compatible with 0.x.

### Added

- `Client` covering the Platform API, named after the TypeScript SDK (`@youversion/platform-core`): Bibles, passages, verse of the day, languages, search, images, videos, audio Bibles, organizations, fonts, licenses, apps, highlights, notes and data exchange
- `youversion.auth`: Sign in with YouVersion (OAuth PKCE), token exchange and refresh, ID token claims
- `parse_usfm_reference` and `get_adjacent_chapter` helpers
- `Client.paginate` to walk `next_page_token` pages
- `examples/sign_in.py`

### Changed

- Authenticates with an app key (`YOUVERSION_APP_KEY`) instead of a username and password
- One `youversion <method>` CLI command replaces the per-endpoint scripts
- No runtime dependencies (httpx, pydantic, pyjwt and python-dotenv removed)

### Removed

- Async client, pydantic models and the private API endpoints (moments, plans, events, friends, themes, bookmarks, badges, devices)
- `DOCS.md` and `note_to_markdown.py`

## [0.4.0] - 2026-06-26

### Added

- **Social APIs**: Friends, friendships, notifications, and share/invite endpoints
- **Moments extras**: Comments, likes, moment colours/labels, client-side moments
- **Events and devices**: Saved events, event search, device registration
- **Themes, images, videos**: Theme catalog, verse images, video listing
- **Integration tests**: Live API test suite with per-call JSON recording under `results/integration/`
- **Endpoint tests**: Unit tests for HTTP client methods (`tests/test_http_client_endpoints.py`)
- **OpenAPI catalog**: `swagger.yaml` generated from the YouVersion Android app

### Changed

- **Public endpoints**: `get_bible_chapter`, `get_audio_chapter`, `get_moments_configuration`, and `get_moments_votd` now use an unauthenticated HTTP client (Bearer tokens caused `authorization.not_allowed`)
- **Locale defaults**: `get_themes` and `get_friend_suggestions` default to ISO 639-1 `language_tag="en"`
- **Documentation**: Rewrote `README.md`, `DOCS.md`, Sphinx docs, and `examples/` — shorter, no retired APIs, sample responses from integration tests
- **Package management**: Migrated from Poetry to uv (`uv sync`, `uv.lock`, hatchling build backend)

### Removed

- **Retired endpoints** (410/404 on live API): `search_suggest`, `get_badge_items`, `search_moments`, `get_localization_items` and their CLI commands
- User badges remain available via `badges()` on the moments feed

### Fixed

- `delete_saved_event` and `register_device` request bodies
- `verse_of_the_day` now requires authentication
- Bible version lookup: `default_versions[].id` is a language id, not a Bible version id — use `get_bible_versions("eng")` or a known version id such as `1`

## [0.3.0] - 2025-10-11

### Added
- **Comprehensive Documentation**: Complete Sphinx-based documentation with reStructuredText
- **API Reference**: Auto-generated API documentation from docstrings
- **Usage Examples**: Extensive examples covering sync/async patterns, error handling, and advanced usage
- **Documentation Build System**: Sphinx configuration with autodoc, napoleon, and viewcode extensions
- **Documentation Structure**: Organized documentation with separate sections for clients, models, CLI, and examples
- **Cross-References**: Proper cross-referencing between documentation sections
- **Code Examples**: Syntax-highlighted code blocks throughout documentation
- **Build Instructions**: Clear instructions for building and viewing documentation

### Changed
- **Documentation Format**: Migrated from Markdown to reStructuredText for better Sphinx integration
- **Version Management**: Updated version to 0.3.0 across documentation and configuration files
- **Documentation Organization**: Restructured documentation with clear sections and navigation
- **API Documentation**: Enhanced API reference with detailed method signatures and examples

### Fixed
- **Documentation Consistency**: Aligned documentation with current codebase state
- **Missing Documentation**: Added comprehensive coverage for all public APIs
- **Example Accuracy**: Updated all examples to reflect current API usage

## [0.2.1] - 2025-10-10

### ⚠️ Breaking Changes
- **API Status**: YouVersion has made their API private, affecting some client functionality
- **Authentication**: Some endpoints may now require additional authentication
- **Accessibility**: Certain API calls may return authentication errors or be unavailable

### Added
- **Comprehensive Unit Test Suite**: Complete test coverage with mocked I/O operations
- **Test Structure**: Organized tests by component (`test_config.py`, `test_models.py`, etc.)
- **Test Runner**: Added `run_tests.py` for easy test execution
- **Pytest Configuration**: Added `pytest.ini` with async support and coverage reporting
- **Dual Client Support**: Both `AsyncClient` and `SyncClient` implementations
- **Event Loop Management**: Proper async context handling in sync wrapper
- **Poetry Script Integration**: All CLI commands available via `poetry run <command>`
- **OAuth2 Implementation**: Secure token-based authentication
- **Environment Variables**: Support for `.env` file configuration
- **Pydantic Models**: Type-safe data models with validation
- **Automatic Conversion**: Raw API responses converted to structured objects
- **Build ID Detection**: Dynamic Next.js build ID extraction
- **Endpoint Testing**: Automatic endpoint accessibility testing
- **Fallback Mechanisms**: Graceful handling of unavailable endpoints
- **Black & Ruff**: Code formatting and linting
- **VS Code Support**: Debug configurations for CLI and examples
- **Comprehensive Documentation**: README with examples and usage patterns

### Changed
- **Architecture Refactoring**: Follow SOLID, DRY principles
- **Separation of Concerns**: Modularized code into logical components
- **Dependency Injection**: Clean separation between authentication, HTTP, and data processing
- **Interface Segregation**: Abstract base classes for better testability
- **Backward Compatibility**: Maintained existing API while adding async support
- **Error Handling**: Robust error handling and user-friendly messages
- **Output Formats**: Both human-readable and JSON output options

### Fixed
- **Import Organization**: All imports moved to top of files (PEP8 compliance)
- **Circular Import Issues**: Resolved import dependencies
- **Async Mock Warnings**: Fixed AsyncMock configuration in tests
- **Event Loop Management**: Proper handling of async operations in sync wrapper

### Security
- **OAuth2 Authentication**: Secure token-based authentication
- **Credential Management**: Flexible credential handling
- **Environment Variables**: Secure credential storage

## [0.2.0] - 2025-10-10

### Added
- **Login Functionality**: OAuth2 authentication implementation
- **View Moments**: Retrieve user moments and activities
- **View Notes**: Access user notes and annotations
- **Documentation**: Comprehensive documentation and examples
- **Testing**: Basic test structure

### Changed
- **API Client**: Improved client implementation
- **Data Models**: Enhanced Pydantic models
- **CLI Interface**: Basic command-line interface

## [0.0.x] - 2018-10-26

### Added
- **Initial Implementation**: Basic API client functionality
- **Simple Authentication**: Basic credential handling
- **Core Data Models**: Initial Pydantic models
- **CLI Interface**: Basic command-line interface

---

## Development Notes

### Testing Strategy
- All I/O operations are mocked (HTTP requests, file operations)
- Tests cover both success and failure scenarios
- Fast execution without network dependencies
- Comprehensive coverage of all major components

### Architecture Principles
- **SOLID Principles**: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion
- **DRY Principle**: Don't Repeat Yourself
- **Separation of Concerns**: Clear boundaries between components
- **PEP8 Guidelines**: Python code style compliance

### Quality Assurance
- **Type Safety**: Full type hints and Pydantic validation
- **Code Formatting**: Black for consistent code style
- **Linting**: Ruff for code quality checks
- **Testing**: Comprehensive unit test suite
- **Documentation**: Clear examples and usage patterns