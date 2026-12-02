# Termux:API Command Reference

> Verified **2026-12-02** against Termux:API app **v0.53.0** and the `termux-api`
> package **0.60.1** (Android 17 / SDK 37).
>
> This page covers **all 57 commands** shipped by `termux-api-package`.

Termux:API exposes Android hardware and system services to shell scripts and
programs. Commands print JSON when they return structured data; check the exit
code and stderr when a command fails.

---

## 1. Requirements

You need **three** things:

1. The **Termux** app.
2. The **Termux:API** app (`com.termux.api`) — [F-Droid](https://f-droid.org/en/packages/com.termux.api/) or [GitHub releases](https://github.com/termux/termux-api/releases).
3. The **`termux-api` package** inside Termux.

```bash
pkg install termux-api
```

> ⚠️ **Install Termux and Termux:API from the same source.**
>
> Termux, Termux:API and the other plugins share a signing key. Mixing an
> F-Droid Termux with a GitHub Termux:API (or the reverse) fails with
> `INSTALL_FAILED_UPDATE_INCOMPATIBLE`, `INSTALL_FAILED_SHARED_USER_INCOMPATIBLE`,
> or a generic "App not installed". To switch sources, back up, uninstall **all**
> Termux apps and plugins, then reinstall everything from one source.
>
> The Google Play build is an **experimental branch** for Android 11+ with
> missing functionality and bugs; F-Droid or GitHub is recommended for most users.
>
> On the Google Play build, **some Termux:API commands are unavailable**. For
> example, `termux-sensor` reports `Termux:API is not yet available on Google Play`
> (see [termux-play-store/termux-apps#29](https://github.com/termux-play-store/termux-apps/issues/29)).
> Use F-Droid or GitHub for full API coverage.

Quick check:

```bash
termux-battery-status
```

If this prints JSON, the app, the package and the signing key are all correct.

---

## 2. Permission model

Runtime permissions are requested when a command first needs them. Some grants
must be enabled manually in Android Settings.

| Capability | Permission / user action |
|---|---|
| Camera | `CAMERA` |
| Contacts | `READ_CONTACTS` |
| SMS | `READ_SMS`, `SEND_SMS`, `READ_PHONE_STATE` |
| Call log / calls | `READ_CALL_LOG`, `CALL_PHONE` |
| Location | `ACCESS_FINE_LOCATION`; **Android 11+ background location must be granted separately** ("Allow all the time") for `-r updates` |
| Microphone / speech-to-text | `RECORD_AUDIO` |
| Notification list | Notification-listener access (Settings → Notification access) |
| Brightness | `WRITE_SETTINGS` ("Modify system settings") |
| Wallpaper | `SET_WALLPAPER` |
| Sensors / NFC / IR / USB | Hardware-dependent; USB needs the per-device permission flow |
| Shared storage | SAF folder grant via `termux-saf-managedir` |

---

## 3. Device and hardware information

### `termux-battery-status`

Battery status as JSON: health, percentage, temperature, voltage, current,
plugged state, charge counter.

```bash
termux-battery-status
```

```json
{
  "health": "GOOD",
  "percentage": 29,
  "plugged": "UNPLUGGED",
  "status": "DISCHARGING",
  "temperature": 32.8
}
```

### `termux-audio-info`

Audio capabilities as JSON.

```bash
termux-audio-info
```

### `termux-camera-info`

List camera IDs and capabilities as JSON. Use the `id` value with
`termux-camera-photo -c`.

```bash
termux-camera-info
```

### `termux-sensor`

List sensors or stream live sensor data.

```bash
termux-sensor -l                          # list available sensors
termux-sensor -s accelerometer -n 5       # read 5 samples
termux-sensor -c                          # release sensor resources
```

Options: `-a` all sensors (battery impact), `-s` sensor names (partial match),
`-d` delay in ms, `-n` number of samples, `-c` cleanup.

> On the Google Play build this command reports
> `Termux:API is not yet available on Google Play`; use F-Droid or GitHub.

### `termux-telephony-deviceinfo`

Telephony device information as JSON (network, SIM, IMEI where permitted).

```bash
termux-telephony-deviceinfo
```

### `termux-telephony-cellinfo`

Observed cell information from all radios, including neighbouring cells.
May require location permission on newer Android.

```bash
termux-telephony-cellinfo
```

### `termux-usb`

List or access USB devices. Devices cannot be opened directly; access goes
through a file descriptor passed to a command.

```bash
termux-usb -l                 # list devices
termux-usb -r -e "my-tool" /dev/bus/usb/001/002
```

Options: `-r` show permission dialog, `-e command` run with the fd as argument,
`-E` pass the fd as `TERMUX_USB_FD` instead.

### `termux-infrared-frequencies`

Supported IR carrier frequencies as JSON. Hardware-dependent.

```bash
termux-infrared-frequencies
```

---

## 4. Camera, audio and media

### `termux-camera-photo`

Take a photo and save it as JPEG.

```bash
termux-camera-photo -c 0 ~/photo.jpg
```

`-c` selects the camera ID (default `0`; see `termux-camera-info`).
Requires `CAMERA`. On some devices the file can come out empty (known issue
[#514](https://github.com/termux/termux-api/issues/514)).

### `termux-media-player`

Control playback of a media file.

```bash
termux-media-player play ~/song.mp3
termux-media-player info
termux-media-player pause
termux-media-player stop
```

Commands: `help`, `info`, `play [file]`, `pause`, `stop`.

### `termux-media-scan`

Add a file to the Android media store so gallery/music apps can see it.

```bash
termux-media-scan -v ~/photo.jpg
termux-media-scan -r ~/Pictures
```

Options: `-r` recursive, `-v` verbose.

### `termux-microphone-record`

Record audio with the microphone.

```bash
termux-microphone-record -d                       # record with defaults
termux-microphone-record -f ~/rec.m4a -l 30       # 30 seconds
termux-microphone-record -i                       # info about current recording
termux-microphone-record -q                       # stop
```

Options: `-f` output file, `-l` limit in seconds, `-e` encoder
(`aac`, `amr_wb`, `amr_nb`, `opus`), `-b` bitrate, `-r` sample rate,
`-c` channels. Requires `RECORD_AUDIO`.

### `termux-tts-engines`

List available text-to-speech engines as JSON.

```bash
termux-tts-engines
```

### `termux-tts-speak`

Speak text with a system TTS engine.

```bash
termux-tts-speak "Build finished"
termux-tts-speak -l en -r 1.2 -s MUSIC "Hello from Termux"
```

Options: `-e` engine (see `termux-tts-engines`), `-l` language, `-n` region,
`-v` variant, `-p` pitch, `-r` rate, `-s` stream
(`ALARM`, `MUSIC`, `NOTIFICATION`, `RING`, `SYSTEM`, `VOICE_CALL`).

### `termux-speech-to-text`

Convert speech to text and print partial results to stdout.

```bash
termux-speech-to-text
```

Requires a recognition engine and `RECORD_AUDIO`.

---

## 5. UI, clipboard and notifications

### `termux-clipboard-get`

Print the system clipboard text.

```bash
termux-clipboard-get
```

### `termux-clipboard-set`

Set the system clipboard text.

```bash
termux-clipboard-set "Hello from Termux"
echo "piped text" | termux-clipboard-set
```

### `termux-dialog`

Show an interactive dialog and print the result as JSON.

```bash
termux-dialog text -t "Enter your name:"
termux-dialog confirm -t "Continue?"
termux-dialog checkbox -t "Pick tools:" git vim jq
```

Widgets: `confirm`, `checkbox`, `counter`, `date`, `radio`, `sheet`, `spinner`,
`speech`, `text`, `time`. Use `termux-dialog -l` for per-widget options.

### `termux-toast`

Show a transient toast.

```bash
termux-toast "Task completed"
termux-toast -g top -s "Done"
```

Options: `-b` background colour, `-c` text colour, `-g` gravity
(`top`, `middle`, `bottom`), `-s` short duration.

### `termux-notification`

Post a system notification.

```bash
termux-notification -t "Backup" -c "Finished successfully"
termux-notification -t "Build" -c "Done" -i 1001 --ongoing
termux-notification -t "Media" -c "Playing" --type media --media-next "player-next.sh"
```

Key options: `-t` title, `-c` content (or stdin), `-i/--id` id,
`--channel` channel id, `--ongoing`, `--priority`, `--action`,
`--button1..3`, `--led-color`, `--vibrate`, `--image-path`, `--type media`,
`--media-next/pause/play/previous`. On Android 8+ the channel must exist;
create one with `termux-notification-channel`.

### `termux-notification-channel`

Create or delete a notification channel (Android 8+).

```bash
termux-notification-channel builds "Build status"
termux-notification-channel -d builds
```

Use the id with `termux-notification --channel builds`.

### `termux-notification-list`

List currently shown notifications as JSON.

```bash
termux-notification-list
```

Requires notification-listener access in Android Settings.

### `termux-notification-remove`

Remove a notification previously posted with a given id.

```bash
termux-notification-remove 1001
```

### `termux-brightness`

Set screen brightness.

```bash
termux-brightness 128
termux-brightness auto
```

Range `0`–`255`, or `auto`. Requires `WRITE_SETTINGS`.

### `termux-wallpaper`

Set the home or lock screen wallpaper.

```bash
termux-wallpaper -f ~/wall.jpg
termux-wallpaper -u https://example.com/wall.jpg -l
```

Options: `-f` file, `-u` URL, `-l` lock screen (Android 7+).

### `termux-fingerprint`

Prompt for fingerprint authentication and print the result as JSON.

```bash
termux-fingerprint -t "Unlock" -d "Confirm to continue"
```

Options: `-t` title, `-d` description, `-s` subtitle, `-c` cancel text.
Android 6+ with a fingerprint sensor.

### `termux-vibrate`

Vibrate the device.

```bash
termux-vibrate -d 500
termux-vibrate -d 1000 -f     # force even in silent mode
```

`-d` duration in ms (default 1000), `-f` force in silent mode.

### `termux-volume`

Show or change audio stream volume.

```bash
termux-volume              # show all streams
termux-volume music 10
termux-volume ring 5
```

Streams: `alarm`, `music`, `notification`, `ring`, `system`, `call`.

### `termux-torch`

Toggle the LED torch.

```bash
termux-torch on
termux-torch off
```

### `termux-share`

Open the Android share sheet for a file or stdin text.

```bash
termux-share ~/report.pdf
echo "hello" | termux-share -t "Note"
termux-share -a send -d ~/report.pdf
```

Options: `-a` action (`edit`, `send`, `view`), `-c` content type,
`-d` default receiver, `-t` title.

### `termux-download`

Download a URL through the system download manager.

```bash
termux-download -d "Project archive" -p ~/project.zip \
  https://example.com/project.zip
```

Options: `-d` description, `-t` title, `-p` destination path.

---

## 6. Communication

### `termux-contact-list`

List all contacts as JSON. Requires `READ_CONTACTS`.

```bash
termux-contact-list
```

### `termux-call-log`

List call history as JSON. Requires `READ_CALL_LOG`.

```bash
termux-call-log -l 20
termux-call-log -l 10 -o 10     # second page
```

`-l` limit (default 10), `-o` offset.

### `termux-sms-list`

List SMS conversations and messages as JSON. Requires `READ_SMS`.

```bash
termux-sms-list                          # latest 10 messages
termux-sms-list -l 20 -t inbox           # latest 20 inbox messages
termux-sms-list --conversation-list      # conversation view
```

Key options: `-l` message limit, `-o` offset, `-t` type
(`all`, `inbox`, `sent`, `draft`, `outbox`, `failed`, `queued`),
`-c`/`--conversation-list`, `--conversation-limit`,
`--conversation-offset`, `--conversation-return-multiple-messages`,
`--conversation-return-nested-view`, `--message-selection`,
`--message-sort-order`.

### `termux-sms-send`

Send an SMS. Requires `SEND_SMS` (and `READ_PHONE_STATE` for `-s`).

```bash
termux-sms-send -n +15551234567 "Hello from Termux"
termux-sms-send -n +15551234567,+15559876543 "Batch message"
```

`-n` accepts comma-separated numbers; `-s` selects the SIM slot.

### `termux-sms-inbox`

Deprecated. The script prints that it has been replaced by
`termux-sms-list`; use that instead.

```bash
termux-sms-inbox
# termux-sms-inbox: This script has been replaced by termux-sms-list.
```

### `termux-telephony-call`

Open the dialer / place a call. Requires `CALL_PHONE`.

```bash
termux-telephony-call +15551234567
```

---

## 7. Location and connectivity

### `termux-location`

Get the device location as JSON.

```bash
termux-location
termux-location -p network
termux-location -p gps -r updates
```

Options: `-p` provider (`gps`, `network`, `passive`), `-r` request
(`once`, `last`, `updates`). Requires fine location. On Android 11+,
`-r updates` also needs background location ("Allow all the time"); the
API returns an error JSON with instructions otherwise.

### `termux-wifi-connectioninfo`

Current Wi-Fi connection details as JSON (SSID, BSSID, RSSI, link speed).

```bash
termux-wifi-connectioninfo
```

Requires location permission on Android 10+ for SSID/BSSID.

### `termux-wifi-scaninfo`

Last Wi-Fi scan results as JSON.

```bash
termux-wifi-scaninfo
```

Needs location permission; scan results are throttled by Android.

### `termux-wifi-enable`

Toggle Wi-Fi.

```bash
termux-wifi-enable true
termux-wifi-enable false
```

Unreliable on Android 10+ because third-party apps cannot toggle Wi-Fi.

### `termux-nfc`

Read or write NDEF tags.

```bash
termux-nfc -r short
termux-nfc -r full
termux-nfc -w -t "Hello from Termux"
```

Options: `-r short|full`, `-w`, `-t text`. Requires NFC hardware.

### `termux-infrared-transmit`

Transmit an IR pattern.

```bash
termux-infrared-transmit -f 38000 20,50,20,30
```

`-f` carrier frequency in Hz; pattern is comma-separated on/off intervals
and must be shorter than 2 seconds. Hardware-dependent.

---

## 8. Storage and files

Modern Android restricts direct shared-storage access. The SAF commands use
Storage Access Framework URIs; grant a folder once with
`termux-saf-managedir`, then reuse the URI.

```bash
termux-saf-managedir                 # returns a folder URI
termux-saf-dirs                      # list granted folders
termux-saf-ls <folder-uri>           # JSON entries: name, uri, type, length
termux-saf-create -t text/plain <folder-uri> note.txt
termux-saf-write <file-uri> < note.txt
termux-saf-read <file-uri>
termux-saf-stat <file-uri>
termux-saf-rm <file-uri>
```

### `termux-saf-managedir`

Open the system file picker and grant Termux:API access to a folder.
Returns a folder URI (empty string if cancelled).

```bash
termux-saf-managedir
```

### `termux-saf-dirs`

List all folders granted to Termux:API, in the same JSON format as
`termux-saf-ls`.

```bash
termux-saf-dirs
```

### `termux-saf-ls`

List a folder's contents as JSON.

```bash
termux-saf-ls <folder-uri>
```

Entries contain `name`, `uri`, `type`, `length`; folders have type
`vnd.android.document/directory`.

### `termux-saf-stat`

File or folder metadata as JSON.

```bash
termux-saf-stat <uri>
```

### `termux-saf-read`

Read a file URI to stdout.

```bash
termux-saf-read <file-uri> > local-copy.txt
```

### `termux-saf-write`

Write stdin to an existing file URI. Previous contents are erased.

```bash
termux-saf-write <file-uri> < local.txt
```

### `termux-saf-create`

Create a file in a granted folder and return its URI.

```bash
termux-saf-create -t text/plain <folder-uri> note.txt
```

`-t` sets the MIME type; without it `application/octet-stream` is assumed.
Android may rename the file if the name already exists — check the returned
URI with `termux-saf-stat`.

### `termux-saf-mkdir`

Create a directory under a folder URI.

```bash
termux-saf-mkdir <folder-uri> backups
```

### `termux-saf-rm`

Remove a file or folder by URI.

```bash
termux-saf-rm <uri>
```

Exit codes: `0` success, `1` could not delete, `2` other error.

### `termux-storage-get`

Open the system file picker and copy the chosen file to a local path.

```bash
termux-storage-get ~/imported.pdf
```

---

## 9. Automation, security and service

### `termux-job-scheduler`

Schedule a script to run through Android's JobScheduler.

```bash
termux-job-scheduler --script ~/sync.sh --period-ms 900000 \
  --network unmetered --persisted true
termux-job-scheduler -p                # list pending jobs
termux-job-scheduler --cancel 1001
termux-job-scheduler --cancel-all
```

Options: `--job-id`, `--period-ms`, `--network`
(`any`, `unmetered`, `cellular`, `not_roaming`, `none`),
`--battery-not-low`, `--storage-not-low`, `--charging`, `--persisted`,
`--trigger-content-uri`, `--trigger-content-flag`.

> **Android N+ enforces a 15-minute minimum period** (900,000 ms). This is not
> a sub-15-minute cron replacement.

### `termux-keystore`

Manage keys in the Android keystore.

```bash
termux-keystore list
termux-keystore generate mykey -a RSA -s 2048
termux-keystore sign mykey SHA256withRSA < data.bin > sig.bin
termux-keystore verify mykey SHA256withRSA sig.bin < data.bin
termux-keystore delete mykey
```

`generate` supports `-a RSA|EC`, `-s` size, `-u` validity in seconds.

### `termux-api-start`

Start the Termux:API service (debug/lifecycle use).

```bash
termux-api-start
```

If it reports "Not found; no service started", the Termux:API app is missing,
disabled, or from a different signing key.

### `termux-api-stop`

Stop the Termux:API service.

```bash
termux-api-stop
```

---

## 10. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Command hangs or prints nothing | Termux:API app not installed, disabled, or signed with a different key; check the same-source rule in §1 |
| `termux-api-start` says "Not found; no service started" | App missing or not from the same source; reinstall Termux + API app from one source |
| `termux-sensor` says "Termux:API is not yet available on Google Play" | Google Play build limitation; use F-Droid or GitHub |
| `termux-camera-photo` writes an empty file | Device/OEM camera HAL issue; try a different camera id (`termux-camera-info`) — [#514](https://github.com/termux/termux-api/issues/514) |
| `termux-location -r updates` exits after ~30 s | Known updates-mode crash — [#898](https://github.com/termux/termux-api/issues/898) |
| `termux-battery-status` occasionally hangs | Known intermittent hang — [#861](https://github.com/termux/termux-api/issues/861) |
| LocalSocket errors on Android 16+ | Platform/socket compatibility issue — [#799](https://github.com/termux/termux-api/issues/799) |
| `termux-notification-list` returns nothing | Grant notification-listener access in Android Settings |
| `termux-wifi-enable` has no effect | Android 10+ restricts third-party Wi-Fi toggling |
| `termux-sms-inbox` prints a replacement notice | Use `termux-sms-list` |

---

## 11. Verification

| Item | Value |
|---|---|
| Verified | 2026-12-02 |
| Termux:API app | v0.53.0 (`versionCode` 1002) |
| `termux-api` package | 0.60.1 |
| Commands covered | **57 / 57** |
| Device used | Android 17 / SDK 37, Termux `googleplay.2026.10.09` |
| Sources | `termux-api-package/scripts/*.in`, `termux-api` manifest and Java sources |

Report drift against the official repository:

- <https://github.com/termux/termux-api>
- <https://github.com/termux/termux-api-package>
- <https://github.com/termux/termux-app#installation>
