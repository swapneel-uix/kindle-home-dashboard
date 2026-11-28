# Validation record — November 28, 2026

Run during public-package preparation:

- Python unittest discovery: 3 tests passed (frontlight validation, set/readback, HTTP token/input handling).
- Dashboard regression harness: passed with the real UI and HTTP adapter in a mock DOM/XHR environment. Covers movement preview, exact release commit, duplicate end, queued lamp/screen releases, capture/bounds, state 0, invalid coordinates, cancellation, popup precedence and mouse taps. Executed using Node's VM through the desktop tooling; CI runs the same file with Node directly.
- ARM assembly rebuilt with Clang; both original and output hashes matched the documented values.
- Six callback/ABI emulator tests passed, plus pending/expired timer and origin-coordinate release cases, and ordinary-tap preservation. Unicorn 2.1.4.
- Pinned WebLaunch source downloads passed SHA-256 checks; local private bundle generation succeeded; generated inline launcher JavaScript parsed successfully.
- Python compilation and launcher/collector shell syntax checks passed.
- Public-source audit passed. No firmware executable, object file, font, credential export, private cache or generated bundle is included in the public archive.

These are local code/packaging checks, not a fresh hardware installation test. The most recent physical device was not mounted. The latest bottom-bar redraw mitigation and 4 px thumb border still need on-device confirmation. Native drag and integrated light-control hardware evidence is recorded in DEVELOPMENT-JOURNAL.md.

Local-only validation build products were moved outside this public source directory after testing. Rebuild them using the installation guide when needed.
