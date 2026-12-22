# Architecture

```mermaid
flowchart TD
    K[KUAL shortcut] --> L[NativeHome launcher]
    L --> M[Isolated patched Mesquite process]
    L --> P[Kindle Python HTTP server]
    M --> H[Dashboard content window]
    G[Native gesture recognizer] --> B[Five-number JavaScript callback]
    B --> H
    H -->|GET state / POST on release| P
    P -->|Signed UDP, port 38899| W[Selected WiZ lights]
    P -->|lipc powerd properties| D[Battery and Kindle frontlight]
```

## UI and input

`dashboard/app.js` builds up to two cards per page from the server response. Its normal mouse/touch handlers remain for taps and desktop browsers. On Kindle, the parent launcher forwards `kindle.gestures.onpan(ax, ay, bx, by, state)` into the content window's `nativePanUpdate`.

A start captures the slider under a coordinate. Subsequent samples remain attached to that slider even when the finger leaves its rectangle. The percent is clamped and mapped to lamp levels 10–100, or frontlight levels 0–24. Painting is limited to roughly one update per 100 ms; release immediately paints and submits the final coordinate. Duplicate ends are ignored. Blur/unload cancels without inventing a release. An open screen-light popup takes precedence over lamp sliders.

Power switches show confirmed state through their position and contrast. They do not optimistically claim success. Repeated ON/OFF text is hidden; unavailable controls are disabled. Brightness commands turn the corresponding lamp on.

## HTTP adapter

`dashboard/live-controller.js` uses XMLHttpRequest for old WebKit. While awake it polls lamp state every 15 seconds and device state every 30 seconds. Lamp requests are serialized; releases during a busy request enter a queue. For the screen light, the most recent pending level wins. Polling does not overwrite a slider while it is being dragged. Failed requests show a reconnect/error message rather than claiming success.

## Backend

`backend/server.py` uses Python's standard library. It discovers known MAC addresses by local broadcast, caches their IPs, and sends authenticated WiZ UDP messages. Compact JSON parameters include `sigTs`; HMAC-SHA256 is computed using the hex-decoded signing key and encoded as base64. The message includes `env: "pro"`. The implementation was informed by [pywizlight's signing implementation](https://github.com/sbidy/pywizlight/blob/master/pywizlight/utils.py).

After a command it waits about 250 ms, reads state again, and reports verification failures or partial group errors. Parallel workers address the selected bulbs; the HTTP bridge lock serializes higher-level operations. Measurements in this project placed typical command/readback duration around 630–790 ms, separate from input latency.

`ScreenLight` invokes `lipc-get-prop` / `lipc-set-prop` for `com.lab126.powerd flIntensity`; valid levels are integer 0–24. Battery reads use `battLevel`.

## Endpoints

| Method/path | Purpose |
| --- | --- |
| GET `/api/lights` | All selected light states, battery, session command token |
| POST `/api/action` | `power`, `brightness`, `adjust`, or `all` |
| GET `/api/device` | Frontlight state and command token |
| POST `/api/device` | `{"action":"frontlight","level":12}` |

POSTs require `X-Controller-Token`, a trusted Host, and a matching Origin when present. Static serving uses an explicit allowlist. Secrets are outside the web root. The token prevents accidental cross-origin commands; it is not account authentication. Anyone who can reach an exposed server and fetch the token can potentially control the lights. Keep the bind address at loopback and do not port-forward it.

## Startup

`manage.py` checks for an existing compatible server. If replacement is necessary, it checks the managed PID's command line before stopping it. Logs and PID live in `/var/tmp/home-controller`; this is temporary storage. `launcher/bin/prepare.py` checks both executable hashes and places the native runtime in `/var/tmp/native-home`.

No system Mesquite executable or boot script is replaced. The app registry receives only the separate `com.swapneel.NativeHome` handler and its command/unload policy.

The launcher checks for standby API version 4 and restarts an older controller. The authenticated device refresh action requests a full E Ink refresh after the standby overlay appears.
