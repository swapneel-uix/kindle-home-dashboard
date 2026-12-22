# Development journal: from a webpage to native dragging

This is a curated engineering history reconstructed from the saved source, diagnostic artifacts, user photographs, and conversation. It is not a verbatim chat transcript. Credentials, device exports, copied firmware, and unrelated personal material are deliberately omitted. Dates group related work; not every diagnostic has an independently recorded wall-clock timestamp.

## November 18: prove local light control and design the dashboard

We started with a Python server on a Mac and a browser dashboard for Bedroom and Living Room lamps. WiZ local control needed authenticated UDP, not just an ordinary unsigned `setPilot`. The backend kept the export/signing key outside the static directory, generated a browser command token, discovered lights by MAC, and read back state after actions.

Actual light checks included power, brightness changes, and group commands. The first UI went through several layouts, typography and contrast experiments. The approved direction was a quiet monochrome interface suitable for e-ink: clear light names, strong outlines and broad touch targets. Satoshi was used on the owner's device; it is an optional third-party asset and is not bundled in this public source package.

The early README described a Mac-hosted server. That is historical: the final installed system runs on the Kindle itself. Old README files and rejected UI folders were not copied into this repository to avoid conflicting instructions.

## November 19: make it standalone, then investigate dragging

A Kindle Python runtime made it possible to run the server at `127.0.0.1:8081`. KUAL started it and WebLaunch opened the page without ordinary browser chrome. We added battery reporting and a separate screen-light popup. The UI evolved toward continuous rectangular brightness bars, a compact header and bottom group controls.

Tap controls worked, but dragging did not behave like a normal browser. Backend timing and input timing were separated: a light command could take roughly 630–790 ms with verification, but that did not explain the complete lack of movement events while the finger was held.

Several approaches were tried: ordinary HTML range inputs, custom touch handlers, segmented controls and responsiveness trials. The segmented/redesigned screens were rejected or reverted. They were not the final UI.

### Diagnostic progression

| Test | What changed | Observation | Conclusion |
| --- | --- | --- | --- |
| D1 / basic input | Plain element and unstyled range; log DOM events | Taps produced mouse/input/change events; no held movement | The problem was below ordinary slider code |
| P1 | Assign `kindle.gestures.onpan` | Native callbacks occurred, but payload was the literal `param1`; DOM drag events stayed at zero | A native gesture path existed but exposed no useful coordinates |
| P2 | Disable Mesquite's gesture recognizer temporarily | Both native callbacks and DOM movement stayed at zero; slider stayed at 50 | Disabling recognition did not release a hidden DOM touch stream |
| P3 | Run diagnostic in the main application window | 13 native callbacks; one tap produced six DOM events; held moves still zero | The secondary content window was not the sole cause |
| Native inspection | Collect relevant system libraries onto USB and disassemble on Mac | Native drag state and coordinates were available internally | A small isolated bridge could expose them |
| N2 | Patch an isolated executable to pass five numeric arguments | Ten callbacks with chaining coordinates and states 0/1/2/3; many intervals about 500 ms | JavaScript could receive actual movement data |
| N3 | Set manifest `drag-fire-rate:50`; drive a local slider | Responsive according to owner; 176 callbacks, 168 accepted updates, 79 paints; median gap 63 ms | Native input rate could support usable slider previews |
| N4 | Repair native release path and final-coordinate handling | Seven complete drags, seven commits; one incomplete gesture at the test cutoff | Explicit release could commit reliably for completed test gestures |

The counts are observations from individual trials, not performance guarantees. N3 recorded gap min/median/mean/max 10/63/103/871 ms. It reported ten starts, only one end, and eight state-0 callbacks. This exposed a release-state problem rather than merely a rendering problem.

## How we found the missing movement data

We examined Mesquite, its content/config/util/widget libraries, GTK/GDK and WebKit. The collected library files were verified against device-generated hashes. They remain private research inputs rather than repository assets.

The native drag handler held previous and current coordinates as doubles and a gesture state. Its dispatch path already reached a JavaScript callback wrapper, but that wrapper discarded useful data and constructed the placeholder string. The native scrolling path continued separately; it was not equivalent to dispatching DOM `mousemove` or touch events.

We added a separate RX segment to a **copy** of Mesquite, redirected a few specific instructions, passed the native event context to the wrapper, and constructed five JavaScript numbers. The system executable was never overwritten. CPU-emulator tests checked registers, stack alignment, numeric arguments and continuation into the original scrolling path before hardware tests.

## November 20: release semantics and dashboard integration

The `drag-fire-rate` property was found in the configuration parser. Its default was 500 and the timer path treated it as milliseconds. Requesting 50 ms produced the N3 improvement; visual painting was capped at 100 ms to reduce e-ink work.

State 0 was a reset/initial state, not a reliable finger-up signal. The native release branch returned early if no timer was pending. We changed that branch so a recognized drag could still reach state 3 after the timer expired, and copied the actual release coordinates into the payload. A guard preserved ordinary taps: a state-0 release without a pending timer did not synthesize a pan end.

The N4 screenshot showed eight starts and seven ends, seven commits, no state-0 callbacks and no invalid samples. The final row was still a movement sample at about 20,001 ms, the diagnostic's cutoff. The slider preview was 92% while the last completed commit was 5%. That is consistent with a trial ending mid-drag, not proof that the eighth release was lost. No inactivity timeout was used to commit: a user can pause while holding a finger down.

We then integrated the bridge into the real dashboard, forwarding from the launcher to the content window. UI updates stayed local during dragging; release used the existing HTTP action. A busy adapter previously dropped some later requests, so lamp releases were queued and the latest pending screen-light level retained. The owner confirmed the integrated system was working.

## UI cleanup and the recurring footer issue

We made both group buttons secondary, centered the circular screen-light icon, and removed old diagnostic launchers and copied libraries from the device after backing them up on the Mac. Python, KUAL, jailbreak support, the server, private WiZ settings and the NativeHome launcher stayed on the Kindle.

The footer required several iterations because Mesquite could report a viewport shorter than the physical display. Early code used the 758:1024 aspect ratio plus a bottom-gap compensation to keep controls in the touch region. A later cleanup used viewport-fixed positioning. The owner subsequently reported a blank strip under the group buttons, so the Kindle-only code returned to a physical-height panel without that compensation. This creates an important verification requirement: check bottom-edge taps as well as appearance.

## November 27: switches and joined cards

The owner found action labels such as TURN ON / TURN OFF ambiguous when trying to read current state. We changed each control into a switch with a state-dependent thumb position and contrast. The UI was iterated in a simulated browser preview before installation:

1. Replace each power button with a toggle.
2. Put each light in a card.
3. Remove duplicated ON/OFF labels; let the switch communicate state.
4. Square off the cards and switches, join the cards without a gap, and increase internal spacing.
5. Make each thumb flush with its track and add two vertical grip marks.
6. Add a thumb border, then increase it from 1 to 2 and finally 4 px.
7. Remove the toggle focus outline at the owner's request. This is a keyboard-accessibility tradeoff to revisit for a broader audience.

The owner approved and installed the design. They then reported both a bottom gap and recurring bottom-bar refreshes. We removed fixed positioning in the fullscreen layout, guarded unchanged disabled/style writes, guarded repeat fill-width writes, and reduced delayed sizing retries. These were plausible redraw sources found in code, **not a proven complete root cause**.

## November 28: prepare a public project

We assembled the final UI, the matching screen-light backend/manager, native assembly/build scripts, tests, simulated preview and beginner documentation. The most recent device was not mounted during this packaging pass, so the backend comes from the saved screen-brightness source matching the observed on-device API, not a fresh filesystem comparison.

The public tree omits secrets, full firmware and copied libraries. It fetches pinned WebLaunch inputs into a local-only bundle. System fonts replace bundled font binaries, and the personal title becomes “Home.” The server defaults to loopback. The generated launcher and these packaging changes require a clean-install hardware check.

## Outstanding checks

- Confirm the bottom bar no longer refreshes repeatedly while idle.
- Confirm the footer's physical position and tap region agree after status-bar changes and reopening.
- Check the 4 px thumb border and grip lines on the actual e-ink display.
- Validate a clean install built from this repository, not just the owner's existing installation.
- Original source uses MIT. Resolve upstream redistribution permissions before distributing bundled releases.

The native bridge and integrated light control have hardware evidence. The latest footer fix and public packaging do not yet have equivalent confirmation.

## November 30, 2026 — Single-tap standby

The owner reported roughly a day of battery life. We paused both polling loops during standby and kept touch available. A missed release could keep the dashboard awake, so the timeout clears stale drag state and retries busy requests after a second.

Both clocks initially failed to appear because the server rejected the new scripts. We added them to the allowed paths and versioned the startup check. The first overlay left the footer exposed, so we sized it to the dashboard and requested one full refresh to reduce ghosting. The final styling uses an 18 px bold wake label and 2 px black card borders. Hardware refresh quality still needs confirmation.
