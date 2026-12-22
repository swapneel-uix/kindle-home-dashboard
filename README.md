# Kindle Home Dashboard

Turn a Kindle Paperwhite 1 into a local, touch-operated dashboard for two WiZ lights. The Kindle runs the web server itself: a computer is needed for setup, not everyday use.

| Dashboard | Standby |
|:---:|:---:|
| ![Dashboard with bedroom and living room light switches, brightness sliders and group controls](docs/images/dashboard.png) | ![Black standby screen with a white clock and Tap to Wake prompt](docs/images/standby.png) |

*Browser preview with simulated lights at the Paperwhite’s 758 × 1024 resolution.*

The interface has two joined, square light cards; square power switches with grip marks; drag-to-adjust brightness bars; a Kindle screen-light popup; battery level; and All Off / All On controls. Lamp commands are sent when you lift your finger, not on every movement.

**Start with the simulated preview. Kindle installation is experimental and narrowly supported.** The native patch was tested on a **Paperwhite 1 (2012), firmware 5.6.1.1**, with one exact Mesquite checksum. It is not a universal Kindle app or a jailbreak installer.

## Try it on your computer

Install Python 3.9 or newer from [python.org](https://www.python.org/downloads/), download this repository, and open a terminal inside its folder:

```sh
python3 scripts/preview.py
```

Open [the local preview](http://localhost:8082/?kindleFullScreen=1). The two lights, battery and screen light are simulated. It does not read credentials or contact bulbs. Stop the preview with **Control-C** in the terminal. If 8082 is already in use, stop the older preview first.

On Windows, use `py` instead of `python3`. The real Kindle build instructions below were developed on macOS; Windows installation is not validated.

## Install on a Kindle

Read [the step-by-step installation guide](docs/INSTALL.md). You will need an already jailbroken supported Kindle, KUAL, a compatible Kindle Python 3.9 runtime, your own WiZ local-integration export, and a matching firmware executable copied from your own device. No Amazon executable, signing key, jailbreak package, or Python runtime is included here.

The build checks both the original and patched executable hashes. **Do not bypass a mismatch.** Other firmware needs a separate reverse-engineering and validation effort.

## What works, and what remains uncertain

- Native coordinate callbacks reached JavaScript on the real Kindle.
- Dragging felt responsive to the owner; measured median update spacing was about 60–63 ms with a 50 ms requested interval.
- The release patch delivered seven completed gestures with seven local commits in the N4 test.
- The integrated dashboard was confirmed working by the owner on November 20, 2026.
- The revised card/toggle UI was approved in the computer preview and installed November 27.
- **The newest footer redraw mitigation and 4 px thumb border were installed, but no subsequent on-device confirmation is recorded.** Do not describe the footer issue as resolved.
- The redistributable package uses system fonts instead of bundled Satoshi, a generic “Home” title, a loopback server default, and a generated launcher. These packaging changes need a clean-install hardware test.

## Read more

- [Installation and daily use](docs/INSTALL.md)
- [How the pieces fit together](docs/ARCHITECTURE.md)
- [Our development journey and measured results](docs/DEVELOPMENT-JOURNAL.md)
- [Native patch: addresses, states, assumptions and tests](docs/NATIVE-DRAG.md)
- [Troubleshooting and rollback](docs/TROUBLESHOOTING.md)
- [File map and what was intentionally excluded](docs/FILES.md)
- [Security and publication checklist](docs/PUBLISHING.md)
- [Third-party provenance and licensing status](THIRD_PARTY.md)

## Development checks

Python backend checks require no bulbs. JavaScript checks require Node.js:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
node tests/dashboard.cjs
node tests/standby.cjs
python3 scripts/audit.py
```

Native emulator tests additionally require your locally built executable and Unicorn; see [the native guide](docs/NATIVE-DRAG.md). CI intentionally does not contain or fetch Amazon firmware.

## Clock and standby

After 60 seconds without input, the dashboard waits for outstanding commands, pauses polling and lowers the frontlight to zero. A black screen shows a 12-hour clock and **TAP TO WAKE**. Tap once anywhere to restore brightness and fetch current light states. The first tap only wakes the dashboard.

This is application standby. The touchscreen stays available and Wi-Fi remains enabled. Battery savings have not been measured.

## Scope

This release is a two-light dashboard, not a general home-automation platform. The default labels are Bedroom and Living Room Lamp. The configuration helper selects two bulbs from an export and maps them to those labels. This implementation expects signed WiZ local UDP access and does not include an unsigned fallback.

This is an independent project, not affiliated with Amazon, WiZ, or the WebLaunch author.

## License

Original code and documentation are available under the [MIT License](LICENSE.md). Third-party dependencies and Amazon firmware are not covered; see [THIRD_PARTY.md](THIRD_PARTY.md).
