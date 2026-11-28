# Native drag bridge (advanced)

This is a firmware-specific ARM patch, not a browser polyfill. Read this only after the beginner setup guide. The implementation relies on exact instruction addresses and object layouts in the tested executable.

## Inputs and outputs

Original SHA-256: `2d7961b946c3d905eeae01007a7c88eac0f035809b7a30cb8e44c12d863be2a6`

Patched SHA-256: `4f6d1bb0f477fdefc587a1f6ed6cabc6f4ad6a1f50f64c329c1171dafd865242`

The executable is ELF32 ARM EXEC. The builder reuses a PT_NOTE program-header slot for an RX PT_LOAD at file offset `0xa0000`, virtual address `0xb0000`, containing 288 bytes. Original note contents are not deleted. The generated file is run from `/var/tmp/native-home/mesquite` by a separate app ID; `/usr/bin/mesquite` remains intact.

## Investigated path

- Drag constructor `0x2c3dc` sets the default interval to 500 at gesture offset `+0x50`.
- Property parser around `0x2c4cc` recognizes `drag-fire-rate`; the timeout path at `0x36bb8` passes it to `g_timeout_add`. The launcher sets 50 ms.
- Previous coordinates are doubles at `+0x28`, `+0x30`; latest coordinates at `+0x38`, `+0x40`; state is a 32-bit integer at `+0x4c`.
- Native input handler `0x2c0b8` distinguishes motion, press and release. Primary release starts around `0x2c1c0`.
- Drag dispatch at `0x33274` reaches the event helper at `0x34258`, then JavaScript callback dispatch at `0x4a7fc` / wrapper `0x4a4f4`.
- The original wrapper returned a placeholder string. The bridge creates numbers via `JSValueMakeNumber` at PLT `0x1ff20` and calls `JSObjectCallAsFunction` at PLT `0x2118c`.
- The separate native scrolling path continues through the registered handler around `0x630ac` and `0x79c58`. Finding native scroll operations did not establish a DOM movement-event stream.

## Patch sites

| Address | Purpose |
| --- | --- |
| `0x332e4` | Pass the original drag context as callback payload and return to `0x332f0` |
| `0x4a4f4` | Replace placeholder wrapper with five numeric JavaScript arguments |
| `0x2c1c0` | Capture actual release coordinates, with ordinary-tap guard |
| `0x2c1d0` | When timer is absent, skip cancellation but still mark recognized release |

`native/build.json` records expected original/replacement words and bridge symbol offsets. The builder checks the complete input hash and original instructions before producing output, then checks the complete output hash. Do not repurpose it for another firmware by changing only the hash.

## Callback contract

```js
kindle.gestures.onpan = function (aX, aY, bX, bY, state) {
    // Previous/current coordinate pairs and native gesture state.
};
```

| State | Interpretation supported by this investigation |
| --- | --- |
| 0 | Reset/initial state; not a finger-up commit |
| 1 | Recognized drag start |
| 2 | Continuing drag |
| 3 | End of recognized drag; use final coordinates and commit once |

The start can arrive after the finger has moved. The UI tests both coordinate pairs when selecting a slider. Original coordinate-origin behavior remains in place. Hardware demonstrated useful chaining coordinates; not every possible origin/orientation combination was tested. Landscape is disabled in the supplied settings.

## Why release needed its own patch

The old release branch checked a timer-pending byte at `+8` and returned early when it was zero. A finger lift after a timer fired could therefore miss state 3. The patch preserves timer cancellation when needed, but lets both paths set release flags and state 3. It also records the real release point, instead of committing an older movement sample.

A state-0 primary release with no pending timer remains an ordinary tap. We do not synthesize a pan end for it. Pauses while holding do not trigger commits; there is no inactivity-based release guess.

## Local emulator tests

After building the executable:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install unicorn==2.1.4
.venv/bin/python native/test.py
.venv/bin/python native/test-release.py
.venv/bin/python native/test-tap.py
```

Run from the repository root. Tests load local ELF segments into Unicorn and mock JavaScript/GTK functions. They check numeric payloads, missing payload/callback handling, stack alignment and preserved registers, continuation, pending/expired release timers, origin offsets, final coordinates and ordinary-tap preservation. They do not emulate an entire Kindle or its e-ink controller.

## Hardware evidence

N2 established numeric callbacks; N3 established responsive 50 ms requested updates; N4 established one local commit per completed release in the recorded trial. The integrated dashboard then worked with real lights according to the owner. See the journal for counts and limitations.

The original data collectors, disassemblies, object files and firmware executables are not required for daily use. They are omitted from the public tree. The relevant addresses, behavioral findings, assembly and tests are retained here so the investigation is reproducible with a user's own firmware.
