# Kindle Home Dashboard

Turn an old Kindle Paperwhite into a bedside or wall-mounted remote for your WiZ lights. Pick one lamp, a few rooms, or every compatible light in your home. Once set up, the Kindle talks to your lights over your home Wi-Fi. Your computer can stay off.

| Dashboard | Standby |
|:---:|:---:|
| ![Dashboard with bedroom and living room light switches, brightness sliders and group controls](docs/images/dashboard.png) | ![Black standby screen with a white clock and Tap to Wake prompt](docs/images/standby.png) |

*Browser preview with simulated lights at the Paperwhite’s 758 × 1024 resolution.*

## Try your own layout in five minutes

You can try this on a computer without a Kindle, bulbs, or a WiZ account.

1. Install [Python 3.9 or newer](https://www.python.org/downloads/).
2. [Download the project ZIP](https://github.com/swapneel-uix/kindle-home-dashboard/archive/refs/heads/main.zip) and unzip it.
3. Open Terminal on macOS or PowerShell on Windows. Type `cd `, drag the unzipped folder into the window, and press Enter. You should now be in the folder containing `README.md` and `scripts`.
4. Run this example. Replace the names with your own, keeping quotes around names with spaces. On Windows, use `py` in place of `python3`.

```sh
python3 scripts/preview.py --lights "Desk" "Kitchen" "Reading lamp" "Porch"
```

5. Open [the preview](http://localhost:8082/?kindleFullScreen=1). Toggle Desk, drag its brightness bar, and release. Use the arrows beside the clock to see Reading lamp and Porch. **All Off and All On affect every selected light across all pages.**
6. Press **Ctrl+C** in the terminal to stop. Try again with just `--lights "Desk"` for a single lamp, or omit the option to reproduce the screenshot.

The preview uses simulated devices. Nothing you do here changes your real lights.

## Can I use my Kindle?

The hardware build is experimental. Check these before copying anything.

- **Kindle** — The tested model is a 2012 Paperwhite 1 running firmware 5.6.1.1. The build checks an exact firmware file fingerprint. Stop if it differs.
- **Software** — The Kindle needs an existing jailbreak, KUAL (the app launcher), and Kindle Python 3.9. The build was developed on macOS.
- **Lights** — Use WiZ lights that support signed local control. You’ll need a private WiZ local integration export and a network where the Kindle can reach your bulbs.

## Set up your lights

Follow the [step-by-step installation guide](docs/INSTALL.md) in order. It covers backing up the Kindle, copying its own firmware file, building the dashboard on your computer, and launching it through KUAL.

In [step 7](docs/INSTALL.md#7-configure-your-lights-privately), the setup tool lists your real WiZ device names. For example, if it lists Desk (1), Kitchen (2), Reading lamp (3) and Porch (4), enter one of the following.

| Enter | What appears |
| --- | --- |
| `3` | Reading lamp only |
| `2,1,4` | Kitchen and Desk on the first page, Porch on the next |
| `all` | Every listed device in export order. Use this only if all are compatible lights. |

The dashboard uses the names and order you choose. No source edits are needed. Keep the WiZ export and generated `dist/` folder private.

**Testing status** — The original two-light setup was tested on a physical Kindle. Flexible selection and paging have been tested in simulation. A fresh installation of the public build and paging on real hardware still need verification. See [validation notes](docs/VALIDATION.md) for details.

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

This is an independent project, not affiliated with Amazon, WiZ, or the WebLaunch author.

## License

Original code and documentation are available under the [MIT License](LICENSE.md). Third-party dependencies and Amazon firmware are not covered; see [THIRD_PARTY.md](THIRD_PARTY.md).
