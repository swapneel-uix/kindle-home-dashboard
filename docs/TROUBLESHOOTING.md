# Troubleshooting and rollback

## The Kindle drive does not appear

Confirm the device says **USB Drive Mode**. A charging cable or a loose connection may provide power without storage access. Reconnect and check Finder / the file manager. Do not copy files until the expected `extensions` directory is visible.

## The launcher does not appear in KUAL

Check `extensions/NativeHome/config.xml` and `menu.json`, with no extra nested `NativeHome/NativeHome` directory. Reopen KUAL after ejecting. Keep the installed folder name unchanged.

## “Home launch failed” or checksum mismatch

Read `extensions/NativeHome/launch.log` after reconnecting USB. A checksum mismatch is an unsupported input, not something to suppress. Confirm Python exists at the expected path. Runtime logs are `extensions/NativeHome/runtime.log`; server logs are `/var/tmp/home-controller/server.log` (the latter is not directly exposed by USB Drive Mode).

Avoid posting whole logs without reviewing them: logs and startup state can contain local device details. Never share your WiZ export.

## Lights stay offline

Make sure the lights have power, the Kindle is on the same reachable LAN, and local WiZ communication is allowed. Guest-network isolation or blocked UDP broadcast can prevent discovery. Check that the private export has the selected lights and a current key. After a key rotation, replace the private configuration locally and restart the managed server/device. Incorrect device time can matter for timestamped signing. Do not expose the server publicly to solve a local networking issue.

The simulated preview never controls real bulbs. If you are using port 8082 on your computer, simulated behavior is expected.

## Tapping works but dragging does not

Use the **Home Dashboard** KUAL entry. The ordinary browser or an old WebLaunch entry does not run the patched executable. Verify the package contains `bin/mesquite-pan-n2` with the expected patched hash and the generated manifest contains `drag-fire-rate:50`.

DOM mouse/touch movement is not the working input path on this Kindle. Do not assume adding another `touchmove` listener will solve it.

## A slider moves but the bulb changes only on release

This is intentional. The UI previews continuously and sends the final brightness when the finger lifts. Sending every movement would overload the relatively slow command/readback path. A hold is not a release. A cancelled or interrupted drag does not invent a final commit.

## The bottom bar has a gap or keeps refreshing

This issue has occurred on the original device and is **not yet confirmed fixed**. The latest patch uses an absolute-positioned panel, a Kindle-only 758:1024 physical-height calculation, guarded repeated writes, and one delayed layout retry. The launcher also requests one full refresh five seconds after startup; that alone does not explain indefinite refreshes.

Test both the physical bottom position and tap response: painting beyond a shorter reported viewport may not extend its native input region. Record whether the issue occurs immediately, every 15/30 seconds while idle, only during commands, or after opening the screen-light popup. Those timings distinguish layout/startup work from state polling. A computer preview cannot validate e-ink redraw behavior.

For regression comparison, restore your backed-up `dashboard/app.js`, `style.css` and `index.html` together. Keep credentials and the backend intact. Increment the asset query suffix or reopen the app to avoid cached assets.

## Sleep remains disabled after an abnormal exit

The app normally restores the previous `preventScreenSaver` value when it closes. A crash can interrupt cleanup. Restarting the Kindle is the simplest recovery. If you already have a trusted Kindle shell, the setting is `lipc-set-prop -i com.lab126.powerd preventScreenSaver 0`; run it on the Kindle, not the Mac. This repository does not install SSH or remote shell access.

## Roll back or remove the project

Close the dashboard before connecting USB. Restore your backed-up `home-controller` and `extensions/NativeHome` directories, or remove those project directories to remove the launcher from KUAL. Preserve any private export you still need outside the public repository. Do not remove Python/KUAL/jailbreak folders simply because this project uses them.

The app registry may retain an unused `com.swapneel.NativeHome` row after deleting the directory. It does not replace Amazon's application or modify boot startup. Full registry cleanup requires a trusted on-device command and should target only that handler; it is not part of the USB-only uninstall procedure. Temporary runtime files clear on reboot.
