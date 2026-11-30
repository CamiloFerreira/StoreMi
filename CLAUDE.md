# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

StoreMi is a static APK store for the GitHub account `Dotngnix`, published with GitHub Pages at https://dotngnix.github.io/StoreMi/ (repo `Dotngnix/StoreMi`, branch `main`, served from root). There is no build step, no package manager and no test suite.

## Commands

- Preview locally: `python3 -m http.server 8000` in the repo root, then open `http://localhost:8000/`. `localhost` counts as a secure context, so the service worker and PWA install work.
- Regenerate `apps.json` by hand: `GITHUB_TOKEN=<token> python3 scripts/build.py`. Without a token the GitHub API limit is 60 requests per hour, which one run can exhaust.
- Test on a real Android device over USB or Wi-Fi: `adb reverse tcp:8000 tcp:8000`, then open `http://localhost:8000/` in Chrome. Remove it afterwards with `adb reverse --remove tcp:8000`.
- Deploy: push to `main`. Pages rebuilds in 1–2 minutes.

## Architecture

The data flow spans three files:

1. `scripts/build.py` lists the account's public, non-archived repos. For each one it reads `releases/latest` and keeps repos whose latest release has a `.apk` asset. It strips a `-releases` suffix from the name, drops duplicate names, sorts by release date and writes `apps.json`.
2. `.github/workflows/update.yml` runs that script every 30 minutes, on manual dispatch, and when `scripts/build.py` changes. It commits `apps.json` only if it changed. This is how new releases appear without touching the code.
3. `index.html` is the whole UI (inline CSS and JS). It fetches `apps.json` with `cache: "no-cache"`. If that fails, it falls back to calling the GitHub API directly (`fromLive()`), which duplicates the logic in `build.py`. Keep the two in sync: same filters, same name rule, same dedupe.

`apps.json` is generated and committed by the workflow. Expect it to change on `main` without you, so run `git pull --rebase` before pushing.

PWA pieces: `manifest.webmanifest`, `sw.js` and `icons/icon-192.png` and `icons/icon-512.png`. The service worker is network-first for same-origin GET requests, with a cache fallback. Bump `CACHE` in `sw.js` when you change cached files, or phones keep serving the old version.

## Conventions specific to this account

- The release-publishing pattern is a private code repo plus a public `<name>-releases` repo that holds the APKs. The store shows the release repo under the plain app name. Private repos never appear, because the build only sees public ones. To list an app, its release repo must be public and its latest release must contain a `.apk`.
- App icons are optional. The store tries `icon.png` at the root of each repo and falls back to the first letter of the name. Icons for private code repos always fall back.
- `USER` in `index.html` and `STORE_USER` in `scripts/build.py` (default `Dotngnix`) must name the same account.

## Layout gotchas

- `main` is a CSS grid. Keep `grid-template-columns: minmax(0, 1fr)`. Without it, long non-wrapping text widens the column and pushes the Descargar button off screen on phones.
- Mobile rules live in the `@media(max-width:600px)` block. Check changes on a real phone or a narrow viewport, since this was the part that broke.
