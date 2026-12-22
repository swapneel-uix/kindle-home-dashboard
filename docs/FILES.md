# File map

| Path | Purpose |
| --- | --- |
| `dashboard/` | Current UI, native drag callback handler, HTTP adapter and CSS |
| `backend/server.py` | Signed WiZ UDP, static allowlist, device controls and API checks |
| `manage.py` | Start/reuse Kindle-local server with managed PID checking |
| `launcher/` | KUAL metadata, start/run/checksum scripts, settings, pinned upstream manifest |
| `native/bridge.s` | ARM numeric callback and release bridge |
| `native/build.py`, `build.json` | Exact-firmware patch builder and expected patch manifest |
| `native/test*.py` | Unicorn instruction-level regression tests |
| `collector/` | KUAL helper to copy your own Mesquite executable |
| `scripts/preview.py` | Simulated HTTP server, no light networking |
| `scripts/configure.py` | Select and order lights from a private WiZ export |
| `scripts/package.py` | Fetch pinned launcher inputs; build private USB tree |
| `scripts/audit.py` | Check candidate Git files for private/generated artifacts |
| `tests/` | Backend/device and dashboard regression checks |
| `examples/` | Nonfunctional configuration schema example |
| `docs/` | Setup, architecture, history, native notes, troubleshooting, publishing |
| `.github/workflows/check.yml` | Public-source CI without firmware |

Generated artifacts stay private: `private/mesquite-original.bin`, `native/bridge.o`, `native/mesquite-pan-n1`, and `dist/`. The install tree contains a patched firmware copy and generated third-party launcher files, and may contain credentials. Discovery caches, logs, startup snapshots, virtual environments and bytecode are also excluded.

The original workspace had UI trials, USB backups, private WiZ exports, collected libraries, disassemblies and photos. Uploading it wholesale would expose private/proprietary inputs and confuse beginners with rejected instructions. The journal preserves the progression; assembly, patch addresses and tests preserve the relevant implementation. Failed UIs, raw logs and repeated copies are not needed to build this version. No personal photos are included.

## Clock and standby

- `dashboard/clock.js` updates the home clock on minute boundaries.
- `dashboard/standby.js` manages inactivity, the full-screen clock, refresh and wake gestures.
- `tests/standby.cjs` simulates sleep and wake with a mock controller connection.
