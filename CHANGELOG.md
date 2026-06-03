# Changelog

All notable changes to pygamesbot will be documented here.

## [1.0.0] — 2026-04-24

### Added
- Initial public release
- Cross-platform support: Windows, macOS, Linux
- `pygamesbot.target()` — target any game by window title and/or process name
- `pygamesbot.core` — keyboard input, mouse input, movement, image recognition, window management
- `pygamesbot.platform` — OS-specific backends auto-selected at runtime
- `pygamesbot.games.roblox` — Roblox-specific helpers (chat, join/leave game, UI navigation)
- `pygamesbot.bot` — bot state, keybinds, and configurable options
- `pygamesbot.constants` — typed literals for keyboard keys, walk directions, UI actions
- `src/` layout with `pyproject.toml` (hatchling build backend)
- Conditional platform dependencies via PEP 508 environment markers
- GitHub Actions CI across Windows, macOS, Linux × Python 3.10/3.11/3.12
