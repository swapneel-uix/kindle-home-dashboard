# Third-party provenance

## Amazon / Kindle

Mesquite, Kindle.js and system libraries belong to their respective owners. No Amazon executable or shared library is included. The native builder operates on the user's own firmware copy. Do not attach generated executables to public releases. The launcher refers to JavaScript libraries already on the Kindle at `/var/local/mesquite/shared/javascripts`.

## WebLaunch

The fullscreen launcher is based on [PaulFreund/WebLaunch](https://github.com/PaulFreund/WebLaunch). Packaging fetches `bin/index.html`, `bin/config.xml`, and `bin/pillowHelper.js` from revision `4f6013b5bb7debf0dea7af38fb04c7f93a716dd2`, verifies hashes and applies our integration.

The upstream listing inspected during preparation did not show a standalone license file. Public visibility does not by itself grant redistribution rights. Generated upstream files stay in ignored `dist/`. Resolve upstream license/permission before distributing a bundled derivative. Downloading dependencies separately does not itself settle licensing rights.

## Fonts

The owner's installation used Satoshi by Indian Type Foundry / Fontshare. Public packaging uses system Arial/Helvetica and omits font binaries. For matching typography, obtain Satoshi from [Fontshare](https://www.fontshare.com/), read its current terms and configure a local stylesheet. Do not add downloaded fonts to the repository by default.

## WiZ and development tools

Signing was informed by [pywizlight's utility implementation](https://github.com/sbidy/pywizlight/blob/master/pywizlight/utils.py). It is not a runtime dependency. [WiZ's documentation](https://faq.wizconnected.com/hc/cs/7-wiz-v2/faq/548-secure-or-disable-local-network-communication/?f=why-do-i-need-to-migrate-my-app&l=nl&s=ios-migration) describes verified local controls.

Clang assembles ARM code; Unicorn is used for local native tests; Node.js runs dashboard tests. Their binaries are not bundled. KUAL, jailbreak tooling and Kindle Python must be obtained from their maintainers.
