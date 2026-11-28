# Beginner installation guide

## 1. Understand the two folders

The repository is the **public source**. `dist/` is a **private install bundle** generated on your computer. The bundle will contain a patched copy of your firmware and, after configuration, your WiZ key. Never upload `dist/` to GitHub or attach it to an issue.

“Kindle drive” means the USB drive visible in Finder or your file manager. Its root corresponds to `/mnt/us` inside the Kindle. A computer path such as `/Volumes/Kindle/extensions` therefore becomes `/mnt/us/extensions` on the device. The Kindle must show **USB Drive Mode**, not just a charging icon, for file copying.

## 2. Check prerequisites before making changes

The tested setup was:

| Component | Tested setup |
| --- | --- |
| Kindle | Paperwhite 1, 2012, model prefix B024 (not a full serial number) |
| Firmware | 5.6.1.1 |
| CPU | ARMv7 |
| Native display | 758 × 1024 |
| Launcher | KUAL with an `extensions` folder |
| Python | Kindle Python 3.9.8 at `/mnt/us/python3/bin/python3.9` |
| Network | Kindle and the two WiZ lights on the same reachable home LAN |
| Build computer | macOS with Python 3 and Clang ARM target support |

This guide starts **after** jailbreak, KUAL and a compatible Kindle Python package are installed. Their installation differs by device and firmware; this repository does not provide a universal procedure or those packages. Consult the relevant maintainers' instructions, including [MobileRead's Kindle developer forum](https://www.mobileread.com/forums/forumdisplay.php?f=150), rather than installing a package intended for another model. The original setup used K5 jailbreak and Hotfix 2.5; that is historical context, not a recommendation for other devices.

Back up your Kindle's user files first. Leave KUAL, Python and jailbreak support directories in place. The project never replaces `/usr/bin/mesquite` or writes boot configuration.

## 3. Try the computer preview

Run `python3 scripts/preview.py` from the repository root. Open `http://localhost:8082/?kindleFullScreen=1`. Test the switches, brightness bars, group buttons and screen-light popup. Nothing here controls real lights.

## 4. Copy your own firmware executable

1. Connect the Kindle in USB Drive Mode.
2. Copy the repository's `collector` directory to the Kindle's `extensions` directory, naming the copy **HomeFirmwareCopy**.
3. Safely eject the USB drive and disconnect the cable.
4. On the Kindle, open KUAL → **Home firmware copy** → **Copy my Mesquite for local build**.
5. After “Firmware copy saved,” reconnect USB.
6. On your computer, create a `private` directory inside this repository. Copy `extensions/HomeFirmwareCopy/mesquite-original.bin` from the Kindle into it.
7. The collector can now be removed from the Kindle; keep the firmware copy private.

Expected original SHA-256:

```text
2d7961b946c3d905eeae01007a7c88eac0f035809b7a30cb8e44c12d863be2a6
```

A different hash means this patch is unsupported, even if the firmware version label appears similar.

## 5. Build the native bridge on your computer

These commands are run in the repository root, not on the Kindle:

```sh
clang -target armv7-linux-gnueabi -c native/bridge.s -o native/bridge.o
python3 native/build.py --input private/mesquite-original.bin
```

On macOS, install Apple's Command Line Tools if `clang` is unavailable. The expected generated output is `native/mesquite-pan-n1`. This historical filename does **not** mean it contains the earlier N1 patch: it contains the final N4 release fix.

Expected patched SHA-256:

```text
4f6d1bb0f477fdefc587a1f6ed6cabc6f4ad6a1f50f64c329c1171dafd865242
```

Both checksums are enforced by the builder. If the assembled output differs, stop rather than editing the expected hash.

## 6. Assemble the install bundle

Read [THIRD_PARTY.md](../THIRD_PARTY.md) first. The packager downloads three pinned WebLaunch source files from the upstream repository and verifies their hashes. It produces a local bundle; it does not grant redistribution rights for those files.

```sh
python3 scripts/package.py
```

It creates `dist/home-controller` and `dist/extensions/NativeHome`. Use a fresh `dist` directory for release testing; rebuilding merges into an existing directory and preserves private configuration.

## 7. Configure your lights privately

Get a local-integration export from your own WiZ home. App menus can vary: look under Home settings / Integrations / Local integrations. The required fields are `udp_signing_key` and a `devices` list with `name` and `mac_address`. [WiZ explains verified local controls here](https://faq.wizconnected.com/hc/cs/7-wiz-v2/faq/548-secure-or-disable-local-network-communication/?f=why-do-i-need-to-migrate-my-app&l=nl&s=ios-migration). Keep local communication enabled; this project uses the key rather than requiring you to disable verification.

Save the export outside the repository, then run:

```sh
python3 scripts/configure.py /path/to/your/private-export.json
```

Choose two different lights from the displayed names. The helper stores only the required fields, maps the selected lights to Bedroom and Living Room Lamp, and writes `dist/home-controller/private/wiz-export.json`. It does not print the key. The example JSON in `examples/` is a schema illustration, not a working configuration.

For different displayed names, update the backend labels in `Bridge.__init__` and the initial labels in `dashboard/live-controller.js` consistently. Keep the IDs `bedroom` and `living-room` unless you also update `manage.py` and tests. The matching terms in the backend must still match the names in your private export. More than two cards needs layout and backend work.

## 8. Copy to the Kindle

With USB Drive Mode active:

- Copy `dist/home-controller` to the Kindle drive root.
- Copy `dist/extensions/NativeHome` into the Kindle's existing `extensions` folder.
- If updating an existing installation, back up those two directories first. Preserve its `home-controller/private` directory; never overwrite working credentials with an example.
- Keep the folder name `NativeHome`: the scripts and app registration refer to it.
- Safely eject, then unplug the cable.

Open **KUAL → Home Dashboard → Open home dashboard**. Wait for Wi-Fi and the local server to start. The launcher verifies the firmware and patched binary, copies the executable to `/var/tmp/native-home`, and registers its own app ID. The original Amazon executable remains untouched.

## 9. Verify on real hardware

1. Check both switches reflect actual light states.
2. Toggle each light; verify the real bulb changes and the UI agrees.
3. Drag a brightness bar, pause without lifting, then lift. The visual preview should follow movement; the light command should be sent on release.
4. Try two quick successive drags, then All Off / All On.
5. Test the screen-brightness popup.
6. Check footer position, tapping at the bottom edge, and whether the bottom bar redraws while idle for at least 60 seconds.

The last item is particularly important: the latest footer mitigation has not yet been confirmed by the original owner. See [troubleshooting](TROUBLESHOOTING.md).

## Daily use

The computer is not required. Reopen the KUAL shortcut after a reboot. The launcher requests Wi-Fi and prevents sleep while open; its cleanup attempts to restore the previous sleep-prevention setting. The power button is configured to close the app. If the application crashes and sleep remains disabled, restart the Kindle or use the recovery guidance. There is no automatic start at boot.

No SSH connection is required for installation. USB Drive Mode does not provide a shell into the system partition.
