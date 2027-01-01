# Contributing

Bug reports, translations, artwork and code are all welcome.

1. Run `tests/run.sh`. It takes a few seconds and needs no root.
2. For a change to one package, `./build.sh --fast --debs` builds the `.deb`s into `out/`.
3. For installer or boot changes, build an ISO with `--fast` and start it with
   `tests/vm.sh out/ar-os-1.2-amd64.iso`.

Guidelines:

- Prefer a Debian package or a configuration default to new code.
- Write interface text in plain words. If a beginner has to look it up, rephrase it.
- Never preselect proprietary software, and always label it.
- New artwork belongs in `packages/ar-os-theme/gen` as code, using the shared tokens.

By contributing you agree to license your work under the GPL, version 3 or later.
