#!/usr/bin/env python3
"""Validate the termux-commands repository.

Checks:
  * all A-Z command files exist and are non-empty
  * every command heading starts with its file's letter
  * no command heading appears twice
  * relative Markdown links resolve
  * code fences are balanced and ``json`` blocks contain JSON
  * COMMAND_INDEX.md covers every unique command heading
  * TERMUX_API.md covers every known Termux:API command (57)
  * optional: every ``pkg install <name>`` exists in the Termux package index

Usage:
  python3 scripts/validate.py
  python3 scripts/validate.py --index          # regenerate COMMAND_INDEX.md
  python3 scripts/validate.py --packages /tmp/Packages.gz
"""

import argparse
import collections
import gzip
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERRORS = []
WARNINGS = []

# Packages that live in termux-x11 rather than termux-main.
X11_PACKAGES = {"x11-repo", "xclip", "xfce4", "tigervnc"}

API_COMMANDS = """termux-api-start
termux-api-stop
termux-audio-info
termux-battery-status
termux-brightness
termux-call-log
termux-camera-info
termux-camera-photo
termux-clipboard-get
termux-clipboard-set
termux-contact-list
termux-dialog
termux-download
termux-fingerprint
termux-infrared-frequencies
termux-infrared-transmit
termux-job-scheduler
termux-keystore
termux-location
termux-media-player
termux-media-scan
termux-microphone-record
termux-nfc
termux-notification
termux-notification-channel
termux-notification-list
termux-notification-remove
termux-saf-create
termux-saf-dirs
termux-saf-ls
termux-saf-managedir
termux-saf-mkdir
termux-saf-read
termux-saf-rm
termux-saf-stat
termux-saf-write
termux-sensor
termux-share
termux-sms-inbox
termux-sms-list
termux-sms-send
termux-speech-to-text
termux-storage-get
termux-telephony-call
termux-telephony-cellinfo
termux-telephony-deviceinfo
termux-toast
termux-torch
termux-tts-engines
termux-tts-speak
termux-usb
termux-vibrate
termux-volume
termux-wallpaper
termux-wifi-connectioninfo
termux-wifi-enable
termux-wifi-scaninfo""".split()


def rel(path):
    return os.path.relpath(path, ROOT)


def read(path):
    return open(path, encoding="utf-8", errors="replace").read()


def error(msg):
    ERRORS.append(msg)


def warn(msg):
    WARNINGS.append(msg)


def command_headings():
    """Return {command: (file, letter)} for every ## `command` heading."""
    found = {}
    commands_dir = os.path.join(ROOT, "commands")
    for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        path = os.path.join(commands_dir, letter + ".md")
        if not os.path.exists(path):
            error(f"missing command file: commands/{letter}.md")
            continue
        if os.path.getsize(path) == 0:
            error(f"empty command file: commands/{letter}.md")
            continue
        text = read(path)
        for m in re.finditer(r"^## `([^`]+)`", text, re.M):
            cmd = m.group(1).strip()
            if cmd in found:
                error(f"duplicate command heading: `{cmd}` in {found[cmd][0]} and commands/{letter}.md")
            found[cmd] = (f"commands/{letter}.md", letter)
            if not cmd.lower().startswith(letter.lower()):
                error(f"`{cmd}` is documented under {letter}.md but starts with '{cmd[0]}'")
    return found


def check_links_and_fences():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", "node_modules"}]
        for fname in filenames:
            if not fname.endswith(".md"):
                continue
            path = os.path.join(dirpath, fname)
            text = read(path)
            for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
                target = m.group(1).strip()
                if target.startswith(("http://", "https://", "#", "mailto:", "tel:")):
                    continue
                target = target.split("#")[0]
                if not target:
                    continue
                resolved = os.path.normpath(
                    os.path.join(os.path.dirname(path), urllib.parse.unquote(target))
                )
                if not os.path.exists(resolved):
                    error(f"broken link in {rel(path)}: {target}")

            in_fence = False
            marker = 0
            fence_lang = ""
            body = []
            for lineno, line in enumerate(text.splitlines(), 1):
                fence = re.match(r"^(`{3,})(.*)$", line)
                if not in_fence:
                    if fence:
                        in_fence = True
                        marker = len(fence.group(1))
                        fence_lang = fence.group(2).strip()
                        body = []
                else:
                    if fence and len(fence.group(1)) >= marker and not fence.group(2).strip():
                        if fence_lang == "json":
                            content = "".join(body).strip()
                            if content and not content.startswith(("{", "[")):
                                error(
                                    f"json fence at {rel(path)}:{lineno} contains non-JSON text"
                                )
                        in_fence = False
                    else:
                        body.append(line)
            if in_fence:
                error(f"unbalanced code fence in {rel(path)}")


def check_index(found):
    path = os.path.join(ROOT, "COMMAND_INDEX.md")
    if not os.path.exists(path):
        error("missing COMMAND_INDEX.md")
        return
    text = read(path)
    indexed = set()
    current = None
    for line in text.splitlines():
        heading = re.match(r"^## ([A-Z])$", line.strip())
        if heading:
            current = heading.group(1)
            continue
        if current and line.strip().startswith("`"):
            for part in line.strip().split(" · "):
                indexed.add(part.strip().strip("`"))
    documented = set(found)
    missing = documented - indexed
    extra = indexed - documented
    if missing:
        error(f"COMMAND_INDEX.md is missing {len(missing)} commands: " + ", ".join(sorted(missing)[:10]))
    if extra:
        error(f"COMMAND_INDEX.md lists {len(extra)} unknown commands: " + ", ".join(sorted(extra)[:10]))
    m = re.search(r"\*\*(\d+) unique commands\*\*", text)
    if not m:
        error("COMMAND_INDEX.md does not state its command count")
    elif int(m.group(1)) != len(documented):
        error(f"COMMAND_INDEX.md says {m.group(1)} commands but {len(documented)} are documented")


def check_api_coverage():
    path = os.path.join(ROOT, "TERMUX_API.md")
    if not os.path.exists(path):
        error("missing TERMUX_API.md")
        return
    text = read(path)
    documented = set(re.findall(r"^### `(termux-[a-z0-9-]+)`", text, re.M))
    expected = set(API_COMMANDS)
    missing = expected - documented
    if missing:
        error(f"TERMUX_API.md is missing {len(missing)} API commands: " + ", ".join(sorted(missing)))
    if documented - expected:
        warn("TERMUX_API.md documents commands not in the known list: " + ", ".join(sorted(documented - expected)))


def check_readme():
    path = os.path.join(ROOT, "README.md")
    if not os.path.exists(path):
        error("missing README.md")
        return
    text = read(path)
    for needle in ("37 modules", "12 stages", "all 57"):
        if needle not in text:
            error(f"README.md does not contain expected text: {needle!r}")


def parse_package_index(path):
    names = set()
    provides = set()
    opener = gzip.open if path.endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("Package: "):
                names.add(line.split(": ", 1)[1].strip())
            elif line.startswith("Provides: "):
                provides.update(line.split(": ", 1)[1].split())
    return names | provides


def check_pkg_installs(names):
    if names is None:
        return
    pattern = re.compile(r"\bpkg install\s+([^\n`|]+)")
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in {".git", "node_modules"}]
        for fname in filenames:
            if not fname.endswith(".md") or fname == "CHANGELOG.md":
                continue
            path = os.path.join(dirpath, fname)
            for lineno, line in enumerate(read(path).splitlines(), 1):
                lowered = line.lower()
                if "fails" in lowered or "does not work" in lowered:
                    continue
                for m in pattern.finditer(line):
                    raw = m.group(1).strip().strip("\"'")
                    for token in raw.split():
                        token = token.strip("\\")
                        if not re.fullmatch(r"[a-z0-9][a-z0-9+.-]*", token):
                            continue
                        if token in names or token in X11_PACKAGES or token in {"name", "x", "package"}:
                            continue
                        error(f"unknown package `{token}` in {rel(path)}:{lineno}")


def build_index(found):
    letters = collections.defaultdict(set)
    for cmd in found:
        letter = cmd[0].upper()
        letters[letter if letter.isalpha() else "#"].add(cmd)

    lines = [
        "# Command Index",
        "",
        "All commands documented in `commands/`, grouped by first letter.",
        "",
        f"**{len(found)} unique commands** across 26 letter files.",
        "",
        "> Termux:API commands are documented separately in [TERMUX_API.md](TERMUX_API.md) — all 57 are covered there.",
        "",
        "---",
        "",
    ]
    for letter in sorted(letters):
        cmds = sorted(letters[letter], key=str.lower)
        lines += [f"## {letter}", "", " · ".join(f"`{c}`" for c in cmds), ""]
    lines += [
        "---",
        "",
        f"_Generated from the actual `##` headings: {len(found)} commands. Regenerate with `python3 scripts/validate.py --index`._",
        "",
    ]
    with open(os.path.join(ROOT, "COMMAND_INDEX.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"regenerated COMMAND_INDEX.md ({len(found)} commands)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", action="store_true", help="regenerate COMMAND_INDEX.md")
    parser.add_argument("--packages", help="Packages.gz (or Packages) to validate pkg install names")
    args = parser.parse_args()

    found = command_headings()
    if args.index:
        build_index(found)
    check_links_and_fences()
    check_index(found)
    check_api_coverage()
    check_readme()
    if args.packages:
        if not os.path.exists(args.packages):
            error(f"package index not found: {args.packages}")
        else:
            check_pkg_installs(parse_package_index(args.packages))

    for w in WARNINGS:
        print(f"warning: {w}")
    for e in ERRORS:
        print(f"error: {e}")
    if ERRORS:
        print(f"\n{len(ERRORS)} error(s)")
        return 1
    print("OK: repository validation passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
