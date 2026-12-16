# Release SSG

SSG 0.2.0 is distributed as `ssg-0.2.0.clutch`, a runnable Slug archive. The
full Slug 0.10.0 release runs it on supported POSIX systems. The archive
contains SSG modules, built-in assets, and dependency pins. Slug fetches the
pinned clutches into its cache as needed.

## Prepare the files

From the SSG checkout, set `SLUG_HOME` to the absolute path of the full Slug
release directory. Confirm the version in `project.toml`, then run:

```sh
"$SLUG_HOME/bin/slug" deps fetch
SLUG_OFFLINE=1 python3 scripts/verify-website.py
SLUG_OFFLINE=1 sh scripts/prepare-release.sh
(cd dist/release && shasum -a 256 -c SHA256SUMS)
```

The script packs twice and compares the bytes. It then runs the archive from a
temporary directory outside the checkout, initializes a site, and checks and
builds it. The build verifies a rewritten link and the embedded search script.
The archive and `SHA256SUMS` are written to `dist/release/` after those checks
pass.

## Review and publish

1. Review the [0.2.0 release notes](release-notes/0.2.0.md) and the
   changelog. Move the Unreleased entries into a dated 0.2.0 section when
   finalizing the release.
2. Tag the reviewed release commit `v0.2.0` and push the tag. Pack from that
   commit, then attach `dist/release/ssg-0.2.0.clutch` and
   `dist/release/SHA256SUMS` to a GitHub release draft. Keep the generated
   files out of Git.
3. Verify the download after publishing. Run these commands from a directory
   outside the SSG checkout:

   ```sh
   release=https://github.com/sluglang/ssg/releases/download/v0.2.0
   curl --fail --location --remote-name "$release/ssg-0.2.0.clutch"
   curl --fail --location --remote-name "$release/SHA256SUMS"
   shasum -a 256 -c SHA256SUMS
   "$SLUG_HOME/bin/slug" ./ssg-0.2.0.clutch --help
   ```
