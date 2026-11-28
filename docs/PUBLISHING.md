# Publishing to GitHub

Publish this repository directory only. The parent workspace contains private exports, backups and firmware research inputs.

## Before the first push

1. The project repository is `swapneel-uix/kindle-home-dashboard` (public).
2. Original code and documentation use the MIT License, selected by the owner.
3. Read THIRD_PARTY.md; do not publish generated bundles before resolving upstream rights.
4. Run checks:

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
node tests/dashboard.cjs
python3 scripts/audit.py
```

5. Review candidate files and stage source only:

```sh
git status --short
git add README.md LICENSE.md THIRD_PARTY.md .gitignore .github backend dashboard native launcher collector scripts tests examples docs manage.py
git diff --cached --stat
git diff --cached
python3 scripts/audit.py
```

There must be no `dist/`, `private/`, real WiZ export, MAC/IP mapping, original/patched firmware, object file, log, personal photo, virtual environment or author-machine path staged. The audit is a useful guard, not a guarantee of detecting all secrets. Gitignore does not protect already-tracked files; the audit also checks tracked paths.

## Commit and push

```sh
git commit -m "Document and package Kindle home dashboard"
```

Create an empty GitHub repository without an auto-generated README. Use the remote commands GitHub shows, replacing OWNER and REPOSITORY:

```sh
git remote add origin https://github.com/OWNER/REPOSITORY.git
git push -u origin main
```

The commands above also apply to forks; use your own repository owner and name.

## Release notes

State the exact PW1/firmware/checksum limits. Distinguish confirmed native dragging and light control from the unconfirmed latest footer fix and untested clean public-package install. Publish source only until licensing and hardware checks are complete. A private install bundle is not a safe public release asset merely because this project generated it.
