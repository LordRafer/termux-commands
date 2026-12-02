# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/), and the
project does not yet use semantic versioning.

## [Unreleased] — 2026-12-02

### Added

- **Complete Termux:API reference** (`TERMUX_API.md`): all **57** commands
  shipped by `termux-api-package`, grouped by task, with usage, examples, and
  permission notes.
- **Permission matrix** for camera, contacts, SMS, call log, location,
  microphone, notification-listener, brightness, wallpaper, sensors, NFC, IR,
  USB, and SAF storage.
- **Install-source and signature guidance**: Termux and all plugins must come
  from one source/signing key; Play Store is an experimental branch with
  missing functionality (some Termux:API commands are unavailable).
- **Android-version caveats**: Android 11+ background location, SAF scoped
  storage, JobScheduler's 15-minute minimum, notification channels, Wi-Fi
  toggling/scan restrictions.
- **Troubleshooting table** covering API hangs, empty camera files, location
  update crashes, battery-status hangs, Android 16+ LocalSocket errors, and
  notification-listener access.
- **Version pinning**: Termux:API app v0.53.0, `termux-api` package 0.60.1,
  verified 2026-12-02.
- **Repository validator** (`scripts/validate.py`): checks A–Z files,
  duplicate/wrong-letter headings, relative links, code-fence balance and JSON
  fences, `COMMAND_INDEX.md` coverage, 57/57 API coverage, README counts, and
  optional `pkg install` names against the live Termux package index.
- **CI content-validation job** (`.github/workflows/ci.yml`): downloads the
  `termux-main` aarch64 `Packages.gz` and runs the validator on every push and
  pull request.
- **Termux:API quick reference** in `CHEATSHEET.md`.
- **Networking package guide** in `NETWORKING.md`, plus an install hint for
  `host`.
- **Termux:API app note** in `LEARNING_PATH.md`.
- This changelog.

### Fixed

- `commands/K.md` was a byte-for-byte copy of `commands/J.md` (including the
  “J Commands” title). It now documents `kill`, `killall`, and `keytool`.
- Stale Play Store claims in `README.md`, `TERMUX_API.md`, and
  `TERMUX_ZERO_TO_HERO.md` (“stopped updating in 2021”).
- `pkg install python-dev` → `pkg install python` (no `python-dev` package).
- `pkg install xclip` now enables `x11-repo` first (`xclip` lives in the X11
  repository).
- `arch` entry now states that Termux does not link it and points to `uname -m`.
- `HACKING_TOOLS.md` no longer implies `pkg install metasploit` works. Only
  `nmap` is packaged in the official repos; the other tools are marked lab-only
  with `proot-distro`/source-build instructions. The reverse-shell snippet was
  removed.
- `COMMAND_INDEX.md` rebuilt from the real headings: **150 commands**, all 26
  letters, no duplicates. It previously listed 60 entries and omitted J, O, Q,
  V, X, and Y.
- README counts: “22 modules” → 37, “11 stages” → 12.
- `LINUX_COMMAND_MINDMAP.md` and `TERMUX_API.md` no longer label non-JSON text
  as `json`.
- `TERMUX_API.md` volume streams now include `system` and `call`.
- Masked phone numbers in SMS/call examples replaced with usable examples.
- `commands/Y.md` no longer treats `yes | command` as a command heading.
- `.github/CONTRIBUTING.md` had an unbalanced code fence around a nested
  example; it now uses a four-backtick fence.

### Verified

- `python3 scripts/validate.py --packages …` passes.
- The patch applies cleanly to a fresh clone of `fdca681` and validates there.
- 57/57 Termux:API commands documented; 150/150 indexed commands; 0 duplicate
  headings; 0 broken relative links.
- Package names checked against the live 3,040-package Termux index, including
  `Provides:` virtual packages (`man` → `mandoc`, `p7zip` → `7zip`).
- Read-only API examples smoke-tested on Android 17: `termux-battery-status`,
  `termux-audio-info`, `termux-camera-info`.
- On the Google Play build, `termux-sensor` reports “Termux:API is not yet
  available on Google Play”; this limitation is documented.

### Not changed

- The A–Z file layout and the 1,433-line Hinglish course were kept.
- Legacy command entries were not retrofitted with the full
  `TEMPLATE.md` fields; `TEMPLATE.md` now notes that new entries should follow
  it and legacy entries can be upgraded incrementally.
